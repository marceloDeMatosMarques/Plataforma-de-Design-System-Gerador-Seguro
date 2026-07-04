"""
Orquestra os agentes de IA para gerar e validar componentes e páginas de um projeto.

Fluxo síncrono e mockável:
  - Em modo mock (settings/admin) nenhuma API é chamada.
  - Cada chamada de IA é registrada como AgentTask (pending → processing →
    completed/failed), com provedor e modelo usados.
  - A validação usa o DSValidator (offline, determinístico) — o "Seguro" do PDGS.
"""
from __future__ import annotations

import json
import re
from django.utils import timezone

from ..models import Agent, AgentTask
from .ai_provider import AIProvider
from .prompt_builder import PromptBuilder
from .validator import DSValidator


class AgentManager:
    def __init__(self, design_system=None, project=None):
        self.design_system = design_system
        self.project = project
        self.provider = AIProvider()
        self.prompt_builder = PromptBuilder(design_system)
        self.validator = DSValidator(design_system) if design_system else None

    # ------------------------------------------------------------------ #
    # Utilidades
    # ------------------------------------------------------------------ #
    def _get_agent(self, specialty: str) -> Agent:
        """Retorna um agente ativo da especialidade; cria um padrão se faltar."""
        agent = Agent.objects.filter(specialty=specialty, is_active=True).first()
        if agent:
            return agent
        return Agent.objects.create(
            name=f"Default {specialty.title()} Agent",
            specialty=specialty,
            system_prompt="Agente padrão gerado automaticamente.",
        )

    def _run_task(self, specialty: str, task_type: str, prompt: str, input_data: dict) -> AgentTask:
        """Executa uma chamada de IA registrando tudo em AgentTask."""
        agent = self._get_agent(specialty)
        task = AgentTask.objects.create(
            agent=agent, project=self.project, task_type=task_type,
            input_data=input_data, status="processing", started_at=timezone.now(),
        )
        try:
            result = self.provider.call(
                prompt, task_type=task_type, provider=agent.provider,
                model=agent.model, temperature=agent.temperature,
                max_tokens=agent.max_tokens,
            )
            task.output_data = {"text": result.text}
            task.provider_used = result.provider
            task.model_used = result.model
            task.status = "completed"
            task.completed_at = timezone.now()
            task.save()
            agent.total_requests = (agent.total_requests or 0) + 1
            agent.save(update_fields=["total_requests"])
            return task
        except Exception as exc:  # noqa: BLE001
            task.status = "failed"
            task.error_message = str(exc)
            task.completed_at = timezone.now()
            task.save()
            raise

    @staticmethod
    def _extract_code(text: str) -> str:
        """Extrai o conteúdo de um bloco ```tsx/```jsx; senão retorna o texto."""
        m = re.search(r"```(?:tsx|jsx|ts|js)?\s*(.*?)```", text, re.DOTALL)
        return (m.group(1) if m else text).strip()

    @staticmethod
    def _extract_json(text: str) -> dict:
        m = re.search(r"```(?:json)?\s*(.*?)```", text, re.DOTALL)
        raw = (m.group(1) if m else text).strip()
        try:
            return json.loads(raw)
        except json.JSONDecodeError:
            return {}

    # ------------------------------------------------------------------ #
    # Operações de alto nível
    # ------------------------------------------------------------------ #
    def analyze_template(self, html: str) -> dict:
        prompt = self.prompt_builder.build_design_analysis_prompt(html)
        task = self._run_task("design", "design", prompt, {"html_len": len(html or "")})
        return self._extract_json(task.output_data.get("text", ""))

    def generate_component(self, spec: dict, atomic_level: str) -> dict:
        """Gera 1 componente, valida offline e retorna código + validação + task."""
        prompt = self.prompt_builder.build_component_prompt(spec, atomic_level)
        task = self._run_task("component", "component", prompt, {"spec": spec})
        code = self._extract_code(task.output_data.get("text", ""))
        validation = (
            self.validator.validate(code) if self.validator
            else {"is_valid": True, "violations": [], "summary": "sem DS para validar"}
        )
        return {"code": code, "validation": validation, "task": task}

    def ensure_component(self, project, name: str, atomic_level: str = "atom"):
        """Garante que existe um ProjectComponent com esse nome no projeto.

        Ao contrário de `generate_project()` (que sempre regenera tudo), este
        método só gera via IA se o componente ainda **não existir** — usado
        pelo PageGenerator para completar componentes que uma página exige
        mas o projeto ainda não tem, sem re-chamar IA para o que já existe.
        """
        from projects.models import ProjectComponent

        existing = ProjectComponent.objects.filter(project=project, name=name).first()
        if existing:
            return existing

        self.project = project
        self.design_system = project.design_system
        self.prompt_builder = PromptBuilder(self.design_system)
        self.validator = DSValidator(self.design_system)

        out = self.generate_component({"name": name}, atomic_level)
        comp, _ = ProjectComponent.objects.update_or_create(
            project=project, name=name,
            defaults={
                "atomic_level": atomic_level,
                "code": out["code"],
                "validation": out["validation"],
            },
        )
        return comp

    def generate_page(self, project, template) -> dict:
        """Gera o código de uma página completa a partir de um PageTemplate.

        Reaproveita o agente de especialidade 'component' (mesmo usado para
        gerar componentes isolados) e o mesmo pipeline de extração/registro de
        AgentTask — uma página é, na prática, uma composição maior deles.
        """
        from projects.models import ProjectComponent

        self.project = project
        self.design_system = project.design_system
        self.prompt_builder = PromptBuilder(self.design_system)

        components = list(
            ProjectComponent.objects.filter(project=project, name__in=template.required_components)
        )
        components_code = "\n\n".join(f"// {c.name}\n{c.code}" for c in components)

        prompt = self.prompt_builder.build_page_prompt(template, components_code)
        task = self._run_task("component", "page", prompt, {"template": template.slug})
        code = self._extract_code(task.output_data.get("text", ""))
        return {"code": code, "task": task, "components": components}

    def generate_project(self, project) -> dict:
        """Gera todos os componentes obrigatórios do tipo do projeto.

        Cria/atualiza projects.ProjectComponent, valida cada um e atualiza o
        status do projeto. Retorna um resumo.
        """
        from projects.models import ProjectComponent

        self.project = project
        self.design_system = project.design_system
        self.prompt_builder = PromptBuilder(self.design_system)
        self.validator = DSValidator(self.design_system)

        project.status = "generating"
        project.save(update_fields=["status"])

        required = project.project_type.required_components or []
        results = []
        try:
            for spec in required:
                level = spec.get("atomic_level", "atom")
                out = self.generate_component(spec, level)
                comp, _ = ProjectComponent.objects.update_or_create(
                    project=project, name=spec["name"],
                    defaults={
                        "atomic_level": level,
                        "code": out["code"],
                        "validation": out["validation"],
                    },
                )
                results.append({
                    "name": comp.name,
                    "is_valid": out["validation"]["is_valid"],
                    "violations": len(out["validation"]["violations"]),
                })
            project.status = "ready"
            project.save(update_fields=["status"])
        except Exception as exc:  # noqa: BLE001
            project.status = "draft"
            project.save(update_fields=["status"])
            return {"ok": False, "error": str(exc), "components": results}

        return {
            "ok": True,
            "generated": len(results),
            "all_valid": all(r["is_valid"] for r in results),
            "components": results,
        }
