---
tags: [api, pdgs]
---

# 🔌 API

Ver também: [[COMPONENTS]]

> [!info] Não há API REST
> O PDGS não expõe endpoints HTTP próprios (sem DRF, sem `views.py` com `JsonResponse`). A interação é 100% via Django Admin. O que existe é uma **"API interna"**: funções e classes Python chamadas pelo admin e pelo management command. Esta página documenta essa API interna como se fosse uma API pública, para referência de quem for integrar programaticamente (ex.: um script, ou uma futura API REST).

## Base de acesso

Não aplicável (sem HTTP). Uso: `import` direto dos módulos Python dentro do ambiente Django (`manage.py shell` ou management commands).

## 🔑 Autenticação

Não aplicável no nível de código — a autenticação existente é a do Django Admin (sessão/login), sem tokens de API.

## 📡 "Endpoints" (funções públicas)

### `AIProvider.call()`
`agents.services.ai_provider.AIProvider`

```python
call(
    prompt: str,
    task_type: str = "general",     # "component" | "validation" | "design" | "analysis" | ...
    provider: str = "auto",          # "auto" | "gemini" | "claude" | "openai"
    model: str = "",
    temperature: float = 0.7,
    max_tokens: int = 4000,
) -> AIResult  # dataclass: text, provider, model
```

**Erros:** `AIProviderError` se nenhum provedor estiver disponível ou todos falharem.

### `AgentManager.generate_project()`
`agents.services.agent_manager.AgentManager`

```python
generate_project(project: projects.models.Project) -> dict
# {"ok": bool, "generated": int, "all_valid": bool, "components": [...]}
# ou {"ok": False, "error": str, "components": [...]}
```

### `AgentManager.generate_component()`

```python
generate_component(spec: dict, atomic_level: str) -> dict
# {"code": str, "validation": dict, "task": AgentTask}
```

### `DSValidator.validate()`
`agents.services.validator.DSValidator`

```python
DSValidator(design_system).validate(code: str) -> dict
# {"is_valid": bool, "violations": [{"type", "found", "message", "suggestion"}], "summary": str}
```

**Exemplo de resposta (erro):**
```json
{
  "is_valid": false,
  "violations": [
    {"type": "arbitrary", "found": "p-[20px]", "message": "Valor arbitrário não permitido..."},
    {"type": "color", "found": "text-blue-500", "message": "Cor 'blue' fora do Design System..."}
  ],
  "summary": "2 violação(ões) encontrada(s)."
}
```

### `TemplateAnalyzer.generate_design_system()`
`design_system.services.analyzer.TemplateAnalyzer`

```python
TemplateAnalyzer(html_content: str).generate_design_system() -> dict
# {"colors": {...}, "spacing": {...}, "typography": {...}, "components": [...]}
```

### `BootstrapToTailwindConverter.convert()`
`design_system.services.converter.BootstrapToTailwindConverter`

```python
convert(html: str) -> str
```

### `ProjectExporter.export()`
`design_system.services.exporter.ProjectExporter`

```python
ProjectExporter(project).export() -> str  # caminho da pasta exportada
```

## 📊 Rate limiting

Não implementado no PDGS. Os limites que existem são os **dos provedores externos** (ex.: Gemini ~60 req/min, ~1500 req/dia no free tier) — o `AIProvider` não faz throttling próprio; se o limite estourar, a exceção do SDK sobe e vira `AgentTask.status = "failed"`.

## 🔒 Segurança

- Nenhuma chave de API trafega em resposta nenhuma — ficam apenas em `AISettings`/`.env`, nunca em `output_data` de `AgentTask`.
- O admin mascara as chaves na tela (`PasswordInput`), mas **o valor não é criptografado no banco** — se isso for um requisito, ver [[ROADMAP]].
