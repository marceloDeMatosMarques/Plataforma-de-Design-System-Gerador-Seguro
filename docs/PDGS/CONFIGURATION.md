---
tags: [configuration, pdgs]
---

# 🔧 Configuração

Ver também: [[DEPENDENCIES]] · [[DEPLOYMENT]] · [[USER-GUIDE#Trocar a senha do admin]]

> [!tip] Duas formas de configurar a IA
> 1. **Arquivo `.env`** — usado para semear os valores **uma única vez** (na primeira execução, quando a linha `AISettings` ainda não existe).
> 2. **Admin → Configuração de IA** — **tem prioridade sobre o `.env`** e é a forma recomendada no dia a dia.

> [!warning] Como o `.env` e o painel se relacionam (leia isto — causa confusão)
> - O `.env` é lido **só na primeira vez**, para criar a linha de configuração no banco. **Depois disso, editar o `.env` não muda nada** — quem manda é o banco (o painel do admin).
> - Editar o painel **não reescreve o `.env`** (é de propósito — o Django não mexe no seu arquivo de segredos). O que muda é a linha no banco. O "histórico funcionar mas o .env não mudar" que você notou é exatamente esse comportamento esperado.
> - As chaves aparecem **mascaradas** (`••••`) por segurança — você não consegue ler o valor, mas ele **está salvo**. Para conferir o que está configurado, use o painel **"Situação atual"** no topo da tela (mostra quais provedores têm chave, uma prévia segura `AIza…1234`, e qual seria usado agora).
> - Se você atualizou o `.env` **depois** que a linha já existia e quer puxar esses valores, clique em **"↻ Recarregar chaves do .env"** no painel (reinicie o servidor antes, pois o `.env` é lido na inicialização).

## ⚙️ Variáveis de ambiente (`.env`)

Copie `.env.example` para `.env` e preencha:

```dotenv
# --- Django ---
SECRET_KEY=troque-esta-chave-em-producao
DEBUG=True
ALLOWED_HOSTS=127.0.0.1,localhost

# --- Banco de dados ---
# Dev usa SQLite automaticamente. Produção:
# DATABASE_URL=postgres://user:senha@host:5432/pdgs

# --- IA ---
USE_MOCK_AI=True

GEMINI_API_KEY=
GEMINI_MODEL=gemini-1.5-pro

ANTHROPIC_API_KEY=
CLAUDE_MODEL=claude-sonnet-4-6

OPENAI_API_KEY=
OPENAI_MODEL=gpt-4o
```

| Variável | Obrigatória? | Descrição |
|---|---|---|
| `SECRET_KEY` | Sim (produção) | Chave criptográfica do Django. **Troque antes de expor publicamente.** |
| `DEBUG` | Sim | `True` em dev, **`False` em produção** — nunca deixe `True` exposto (expõe stack traces). |
| `ALLOWED_HOSTS` | Sim (produção) | Lista de domínios separados por vírgula. |
| `DATABASE_URL` | Não | Se ausente, usa SQLite local. Formato `postgres://user:pass@host:port/db`. |
| `USE_MOCK_AI` | Não (padrão `True`) | Ver [[#Modo mock]] abaixo. |
| `GEMINI_API_KEY` | Não | https://aistudio.google.com/app/apikey — grátis, prioritário. |
| `ANTHROPIC_API_KEY` | Não | https://console.anthropic.com/ — pago, usado em tarefas críticas. |
| `OPENAI_API_KEY` | Não | https://platform.openai.com/api-keys — pago, alternativa ao Claude. |

## 🖥️ Painel "Configuração de IA" (recomendado)

Acesse `/admin/core/aisettings/` (redireciona direto para a edição — é singleton). Cada campo tem uma explicação inline no próprio admin:

| Seção | Campos | O que muda |
|---|---|---|
| **Modo de operação** | `use_mock` | Liga/desliga chamadas reais |
| **Google Gemini** | `gemini_api_key`, `gemini_model` | Provedor prioritário/grátis |
| **Anthropic Claude** | `claude_api_key`, `claude_model` | Opcional, tarefas críticas |
| **OpenAI** | `openai_api_key`, `openai_model` | Opcional, alternativa ao Claude |

As chaves aparecem mascaradas (`••••`) mas o valor real é salvo — isso é feito com `forms.PasswordInput(render_value=True)` em `core/admin.py`.

> [!warning] Comportamento de fallback
> Se a tabela `AISettings` ainda não existir (ex.: antes do primeiro `migrate`), o `AIProvider` cai automaticamente para `settings.AI_SETTINGS` (lido do `.env`). Isso é intencional — ver `AIProvider._load_config()`.

## 📋 `config/settings.py` — pontos relevantes

- `env_bool()` / `env_list()` — helpers para ler booleanos e listas do `.env`.
- `DATABASE_URL` é parseado manualmente com `urllib.parse.urlparse` (sem dependência extra como `dj-database-url`).
- `AI_SETTINGS` — dict com a estrutura consumida pelo `AIProvider` quando não há `AISettings` no banco:
  ```python
  AI_SETTINGS = {
      "USE_MOCK": env_bool("USE_MOCK_AI", True),
      "GEMINI": {"api_key": ..., "model": ...},
      "CLAUDE": {"api_key": ..., "model": ...},
      "OPENAI": {"api_key": ..., "model": ...},
  }
  ```
- `EXPORTS_DIR = BASE_DIR / "exports"` — onde o `ProjectExporter` grava os projetos.
- `LANGUAGE_CODE = "pt-br"`, `TIME_ZONE = "America/Sao_Paulo"`.

## 🌍 Configurações por ambiente

| | Desenvolvimento | Produção (planejado — ver [[DEPLOYMENT]]) |
|---|---|---|
| `DEBUG` | `True` | `False` |
| Banco | SQLite | PostgreSQL via `DATABASE_URL` |
| `ALLOWED_HOSTS` | `127.0.0.1,localhost` | domínio real |
| Arquivos estáticos | servidos pelo Django | `collectstatic` + servidor dedicado |

## 🔑 Secrets — como gerenciar

- **Nunca** commitar `.env` — já está no `.gitignore`.
- Chaves de IA: preferir o painel do admin em produção (evita redeploy para rotacionar chave).
- `SECRET_KEY`: gerar uma nova para produção (`django.core.management.utils.get_random_secret_key()`).

## 🎨 Configuração de tema/estilo

Não há tema customizado — usa o Django Admin padrão + `format_html` pontual para badges de cor (ver [[DESIGN-SYSTEM]] para a paleta usada nesses badges).

## 📦 Configuração de dependências

Ver [[DEPENDENCIES]] para a lista completa do `requirements.txt`.
