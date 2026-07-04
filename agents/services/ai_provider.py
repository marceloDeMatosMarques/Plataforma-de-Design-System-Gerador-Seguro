"""
Gerenciador de múltiplos provedores de IA com fallback.

Estratégia:
  - USE_MOCK_AI=True  -> retorna saídas simuladas, SEM chamar nenhuma API (dev sem custo).
  - Gemini é o provedor PRIORITÁRIO (gratuito). Usado para análise/conversão e
    como fallback geral.
  - Claude/OpenAI são OPCIONAIS (pagos). Preferidos em tarefas críticas
    (geração de componentes, validação) quando a chave estiver configurada.

Uso:
    from agents.services.ai_provider import AIProvider

    provider = AIProvider()
    result = provider.call("Seu prompt aqui", task_type="component")
    print(result.text, result.provider, result.model)
"""
from __future__ import annotations

from dataclasses import dataclass

from django.conf import settings


# Tarefas consideradas "críticas" — preferem Claude/OpenAI (se configurados).
CRITICAL_TASKS = {"component", "validation", "page"}


class AIProviderError(RuntimeError):
    """Erro genérico ao chamar um provedor de IA."""


@dataclass
class AIResult:
    text: str
    provider: str
    model: str


class AIProvider:
    """Gerencia execução entre Gemini, Claude e OpenAI com fallback."""

    def __init__(self, config: dict | None = None):
        # Prioridade: config explícito > painel do admin (DB) > .env (settings).
        self.config = config or self._load_config()
        self.use_mock: bool = self.config.get("USE_MOCK", True)

        self._gemini = self.config.get("GEMINI", {})
        self._claude = self.config.get("CLAUDE", {})
        self._openai = self.config.get("OPENAI", {})

    @staticmethod
    def _load_config() -> dict:
        """Lê a config do painel do admin (AISettings); cai no .env se indisponível."""
        try:
            from core.models import AISettings

            return AISettings.load().as_config()
        except Exception:
            # Migrations ainda não aplicadas, tabela ausente, etc.
            return settings.AI_SETTINGS

    # ------------------------------------------------------------------ #
    # Disponibilidade
    # ------------------------------------------------------------------ #
    @property
    def has_gemini(self) -> bool:
        return bool(self._gemini.get("api_key"))

    @property
    def has_claude(self) -> bool:
        return bool(self._claude.get("api_key"))

    @property
    def has_openai(self) -> bool:
        return bool(self._openai.get("api_key"))

    # ------------------------------------------------------------------ #
    # Roteamento principal
    # ------------------------------------------------------------------ #
    def call(
        self,
        prompt: str,
        task_type: str = "general",
        provider: str = "auto",
        model: str = "",
        temperature: float = 0.7,
        max_tokens: int = 4000,
    ) -> AIResult:
        """Escolhe o provedor e executa. Levanta AIProviderError se nada funcionar."""
        if self.use_mock:
            return self._mock(prompt, task_type)

        order = self._resolve_order(task_type, provider)
        if not order:
            raise AIProviderError(
                "Nenhuma API key configurada. Defina GEMINI_API_KEY (ou "
                "ANTHROPIC_API_KEY / OPENAI_API_KEY) no .env, ou mantenha USE_MOCK_AI=True."
            )

        errors: list[str] = []
        for name in order:
            try:
                return self._dispatch(name, prompt, model, temperature, max_tokens)
            except Exception as exc:  # noqa: BLE001 - registra e tenta o próximo
                errors.append(f"{name}: {exc}")

        raise AIProviderError("Todos os provedores falharam -> " + " | ".join(errors))

    def _resolve_order(self, task_type: str, provider: str) -> list[str]:
        """Define a ordem de tentativa de provedores disponíveis."""
        if provider != "auto":
            available = {"gemini": self.has_gemini, "claude": self.has_claude,
                         "openai": self.has_openai}
            picked = [provider] if available.get(provider) else []
            # fallback para Gemini se o provedor pedido não estiver disponível
            if not picked and self.has_gemini:
                picked = ["gemini"]
            return picked

        order: list[str] = []
        if task_type in CRITICAL_TASKS:
            if self.has_claude:
                order.append("claude")
            elif self.has_openai:
                order.append("openai")
        if self.has_gemini and "gemini" not in order:
            order.append("gemini")
        # Garante fallback pago caso Gemini não exista
        for name, ok in (("claude", self.has_claude), ("openai", self.has_openai)):
            if ok and name not in order:
                order.append(name)
        return order

    def _dispatch(self, name, prompt, model, temperature, max_tokens) -> AIResult:
        if name == "gemini":
            return self._call_gemini(prompt, model, temperature, max_tokens)
        if name == "claude":
            return self._call_claude(prompt, model, temperature, max_tokens)
        if name == "openai":
            return self._call_openai(prompt, model, temperature, max_tokens)
        raise AIProviderError(f"Provedor desconhecido: {name}")

    # ------------------------------------------------------------------ #
    # Provedores concretos (imports preguiçosos: SDK ausente não quebra o app)
    # ------------------------------------------------------------------ #
    def _call_gemini(self, prompt, model, temperature, max_tokens) -> AIResult:
        import google.generativeai as genai

        model_name = model or self._gemini.get("model", "gemini-1.5-pro")
        genai.configure(api_key=self._gemini["api_key"])
        gm = genai.GenerativeModel(
            model_name,
            generation_config={"temperature": temperature, "max_output_tokens": max_tokens},
        )
        response = gm.generate_content(prompt)
        return AIResult(text=response.text, provider="gemini", model=model_name)

    def _call_claude(self, prompt, model, temperature, max_tokens) -> AIResult:
        import anthropic

        model_name = model or self._claude.get("model", "claude-sonnet-4-6")
        client = anthropic.Anthropic(api_key=self._claude["api_key"])
        response = client.messages.create(
            model=model_name,
            max_tokens=max_tokens,
            temperature=temperature,
            messages=[{"role": "user", "content": prompt}],
        )
        text = "".join(block.text for block in response.content if block.type == "text")
        return AIResult(text=text, provider="claude", model=model_name)

    def _call_openai(self, prompt, model, temperature, max_tokens) -> AIResult:
        from openai import OpenAI

        model_name = model or self._openai.get("model", "gpt-4o")
        client = OpenAI(api_key=self._openai["api_key"])
        response = client.chat.completions.create(
            model=model_name,
            temperature=temperature,
            max_tokens=max_tokens,
            messages=[{"role": "user", "content": prompt}],
        )
        return AIResult(
            text=response.choices[0].message.content or "",
            provider="openai",
            model=model_name,
        )

    # ------------------------------------------------------------------ #
    # Modo mock
    # ------------------------------------------------------------------ #
    def _mock(self, prompt: str, task_type: str) -> AIResult:
        """Retorna uma saída simulada e determinística para desenvolvimento."""
        if task_type == "component":
            text = (
                "```tsx\n"
                "// [MOCK] Componente gerado sem chamar IA real.\n"
                "export function MockButton() {\n"
                '  return <button className="bg-primary-500 text-white p-md">Mock</button>;\n'
                "}\n"
                "```"
            )
        elif task_type == "validation":
            text = '{"is_valid": true, "violations": [], "suggestions": ["[MOCK] validação simulada"]}'
        elif task_type == "page":
            text = (
                "```tsx\n"
                "// [MOCK] Página gerada sem chamar IA real.\n"
                "export default function MockPage() {\n"
                "  return (\n"
                '    <div className="min-h-screen flex items-center justify-center '
                'bg-neutral-50 p-md">\n'
                '      <div className="bg-white rounded-lg shadow-md p-lg max-w-md w-full">\n'
                '        <h1 className="text-2xl font-bold text-primary-500 mb-md">'
                "Página Mock</h1>\n"
                '        <p className="text-neutral-600">Conteúdo simulado — desligue o '
                "modo de teste para gerar de verdade.</p>\n"
                "      </div>\n"
                "    </div>\n"
                "  );\n"
                "}\n"
                "```"
            )
        elif task_type in {"design", "analysis"}:
            text = (
                '{"colors": {"primary": {"500": "#3b82f6"}}, '
                '"typography": {"families": {"sans": "Inter"}}, '
                '"spacing": {"md": "1rem"}, '
                '"components": [{"name": "Button", "level": "atom"}]}'
            )
        else:
            snippet = prompt[:60].replace("\n", " ")
            text = f"[MOCK:{task_type}] resposta simulada para: {snippet}..."
        return AIResult(text=text, provider="mock", model="mock")
