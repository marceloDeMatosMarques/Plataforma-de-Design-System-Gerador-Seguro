---
tags: [dependencies, pdgs]
---

# 📦 Dependências

Ver também: [[CONFIGURATION]]

Fonte: `requirements.txt`

## Produção

| Pacote | Versão | Por que usamos | Docs |
|---|---|---|---|
| `Django` | `>=5.0,<5.2` | Framework web — ORM, admin, migrations, tudo o core do PDGS | https://docs.djangoproject.com/ |
| `python-dotenv` | `1.0.1` | Carrega `.env` em `config/settings.py` sem depender de variáveis de ambiente do SO | https://pypi.org/project/python-dotenv/ |
| `beautifulsoup4` | `4.12.3` | Parsing de HTML no `TemplateAnalyzer` e `BootstrapToTailwindConverter`, usando o parser nativo `html.parser` | https://www.crummy.com/software/BeautifulSoup/ |
| `google-generativeai` | `0.8.3` | SDK oficial do Gemini — provedor de IA prioritário/grátis | https://ai.google.dev/ |
| `anthropic` | `>=0.40.0` | SDK oficial do Claude — provedor opcional para tarefas críticas | https://docs.claude.com/ |

## Opcionais (comentados no requirements.txt)

| Pacote | Quando habilitar |
|---|---|
| `openai` | Se quiser usar OpenAI como terceiro provedor de fallback |
| `psycopg2-binary` | Ao migrar para PostgreSQL em produção |
| `gunicorn` | Ao fazer deploy (servidor WSGI de produção) |

## ❌ Removida: `lxml`

Estava listada originalmente como parser do BeautifulSoup, mas **nunca foi usada no código** (usamos `"html.parser"`, nativo). Causava falha de instalação no Windows por exigir compilação C sem wheel disponível para Python 3.13 (Microsoft C++ Build Tools). Removida do `requirements.txt` — ver [[TROUBLESHOOTING#❌ Problema: erro ao instalar lxml (Build Tools)]] e [[DEVELOPER-GUIDE#🖥️ Requisitos de sistema (Windows)]].

## Alternativas consideradas

- **`dj-database-url`** em vez do parsing manual de `DATABASE_URL` — descartado para manter zero dependências extras nesta etapa; pode ser adotado se a lógica crescer.
- **DRF (Django REST Framework)** — não usado porque não há necessidade de API REST hoje (ver [[API]]); reconsiderar se surgir um frontend separado.
- **Celery** para geração assíncrona — descartado deliberadamente na Etapa 4 do plano original em favor de execução síncrona + camada mockável, para simplicidade (ver [[ROADMAP]] se o volume crescer).

## Dependências de desenvolvimento

Nenhuma declarada ainda (sem `pytest`, `black`, `ruff`, etc.). Ver recomendações em [[TESTING]] e [[DEVELOPER-GUIDE]].

## Ambiente virtual

Todo o projeto roda dentro de `venv/` (Python 3.13, criado com `python -m venv venv`). Não versionado (`.gitignore`).
