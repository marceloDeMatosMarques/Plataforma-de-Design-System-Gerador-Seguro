---
tags: [readme, pdgs]
---

# PDGS — Plataforma de Design System Gerador Seguro

> Aplicação Django que analisa templates, gera Design Systems em Atomic Design e usa agentes de IA (com fallback entre provedores) para criar e **validar** componentes antes de exportar um projeto pronto para uso.

Ver também: [[PROJECT-OVERVIEW]] · [[ARCHITECTURE]] · [[INDEX]]

## O que ele faz, em uma frase

Você cadastra um **Design System** (cores, tipografia, espaçamentos), escolhe um **tipo de projeto** (ex.: Landing Page), clica **Gerar** — a IA cria os componentes exigidos, um validador offline garante que nenhum deles fuja da paleta — e clica **Exportar** para receber uma pasta Next.js pronta.

## Quick start

```powershell
# 1. Ativar o ambiente virtual (já criado em venv/)
.\venv\Scripts\Activate.ps1

# 2. Copiar variáveis de ambiente (se ainda não existir .env)
copy .env.example .env

# 3. Aplicar migrations
python manage.py migrate

# 4. Carregar dados iniciais (agentes + tipos de projeto)
python manage.py loaddata fixtures\initial_data.json

# 5. Criar um superusuário
python manage.py createsuperuser

# 6. Rodar o servidor
python manage.py runserver
```

Acesse `http://127.0.0.1:8000/admin`.

> [!tip] Modo de teste ligado por padrão
> `USE_MOCK_AI=True` no `.env` — o sistema **não gasta nenhuma chamada de API** até você desligar isso (pelo `.env` ou pelo painel **Configuração de IA** no admin). Veja [[CONFIGURATION]].

## Stack

- **Backend:** Python 3.13 + Django 5.x
- **Banco:** SQLite (dev) — PostgreSQL suportado via `DATABASE_URL`
- **IA:** Google Gemini (prioritário/grátis), Anthropic Claude (`claude-sonnet-4-6`, opcional/pago), OpenAI (opcional/pago)
- **Interface:** Django Admin customizado (não há frontend próprio — ver [[DESIGN-SYSTEM]])

## Estrutura em uma linha por app

| App | Responsabilidade |
|---|---|
| `core` | Configuração global de IA (`AISettings`), editável no admin |
| `design_system` | Modelo de Design System + services offline (analyzer, converter, exporter) |
| `agents` | Agentes de IA, orquestração (`AgentManager`), validador de aderência |
| `projects` | Projetos do usuário, componentes gerados, histórico de exportação |

Detalhes de cada um em [[COMPONENTS]].

## Documentação completa

Veja o hub: [[INDEX]]
