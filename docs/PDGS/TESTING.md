---
tags: [testing, pdgs]
---

# 🧪 Testes

Ver também: [[DEVELOPER-GUIDE]] · [[TROUBLESHOOTING]]

> [!tip] Quer testar o sistema agora, na prática?
> Siga o [[TEST-WALKTHROUGH]] — roteiro guiado passo a passo, do "servidor sobe" até "IA real", com o que esperar em cada passo.

> [!warning] Não há suíte de testes automatizada ainda
> Nenhum arquivo `tests.py`/`test_*.py` existe no projeto. Toda a verificação até agora foi feita **manualmente**, via scripts pontuais no shell do Django e via `django.test.Client` para dirigir o admin. Esta página documenta esse histórico de verificação e a recomendação para automatizá-lo.

## 🛠️ Ferramentas utilizadas (verificação manual)

- `python manage.py check` — validação estrutural do Django.
- Scripts `python -c "..."` com `django.setup()` para chamar services diretamente.
- `django.test.Client` com `force_login()` para simular cliques nos botões do admin (Gerar/Exportar).

## 📁 O que foi verificado, por etapa

### Etapa 1 — Fundação
- `manage.py check` → 0 issues.
- `makemigrations` + `migrate` aplicados sem erro em SQLite limpo.
- `AIProvider` em modo mock retornando `provider="mock"`.

### Etapa 2 — Services offline
- `TemplateAnalyzer` sobre HTML de amostra → extraiu cores, tipografia (`Inter`) e componentes (`Button`, `Card`, `Navbar`).
- `BootstrapToTailwindConverter` → `btn btn-primary` convertido corretamente.
- `DSValidator`:
  - **Teste negativo**: código com `p-[20px]`, `border-[#ff0000]`, `text-blue-500` → **4 violações** detectadas corretamente.
  - **Teste positivo**: código só com tokens do DS → `is_valid: True`.

### Etapa 3 — Telas do admin
Dirigido via `test.Client` autenticado:
- Botão **Gerar** → HTTP 302, projeto muda para `ready`, 5 `ProjectComponent` criados.
- Botão **Exportar** → HTTP 302, projeto muda para `exported`, `export_path` preenchido.
- Página de edição do projeto → HTTP 200, contém selo "Aderente ao DS" e botão "Gerar".
- Listagem de projetos → HTTP 200, contém badge "Exportado".
- Redirecionamento do singleton `AISettings` → HTTP 302 (abre direto a edição).

### Etapa 4 — Pipeline de agentes
- `loaddata fixtures/initial_data.json` → 5 objetos instalados.
- `generate_project demo-landing --export` → **5 componentes gerados, todos válidos**.
- Verificado no banco: `Project.status == "exported"`, `ProjectComponent.objects.count() == 5`, `AgentTask.objects.filter(status="completed").count() == 5`, com `provider_used`/`model_used` registrados.
- Estrutura de arquivos exportada conferida via `find exports/demo-landing -type f`.

> [!example] Exemplo real de verificação (Etapa 2)
> ```python
> from agents.services.validator import DSValidator
> ds = {"color_palette": {"primary": {}, "secondary": {}, "neutral": {}}, "spacing": {"md": "1rem"}}
> ruim = 'className="bg-primary-500 text-blue-500 p-[20px] border-[#ff0000]"'
> r = DSValidator(ds).validate(ruim)
> assert r["is_valid"] is False
> assert len(r["violations"]) == 4
> ```

## 📊 Cobertura atual

**0% automatizada.** 100% da confiança vem de execução manual documentada acima — não há garantia de regressão detectada automaticamente.

## ✍️ Recomendação para automatizar

1. `pip install pytest pytest-django`
2. Criar `<app>/tests/test_<algo>.py` espelhando os cenários já verificados manualmente nesta página — eles já são, na prática, um roteiro de casos de teste.
3. Prioridade sugerida:
   - `DSValidator` (é a peça de segurança do sistema — merece testes unitários primeiro).
   - `AIProvider` em modo mock (determinístico, fácil de testar).
   - Views do admin (`generate_view`/`export_view`) via `django.test.Client`, exatamente como foi feito manualmente.

## 🎯 Boas práticas (para quando a suíte existir)

- Nunca testar contra APIs reais de IA — usar `USE_MOCK_AI=True` ou mockar `AIProvider._dispatch`.
- Isolar banco de teste (Django já faz isso por padrão com `pytest-django`).
- Testar o `DSValidator` com **casos positivos e negativos** lado a lado (como já vem sendo feito manualmente).
