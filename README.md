# PDGS — Plataforma de Design System Gerador Seguro

> Aplicação Django que analisa templates (Bootstrap/Tailwind), extrai um Design System real (cores, tipografia, espaçamento), gera componentes e páginas completas via agentes de IA — com um validador offline que garante que nada foge da paleta antes de exportar um projeto Next.js pronto.

## O que ele faz, em uma frase

Você aponta um template HTML (ou várias páginas do mesmo site) para a tela **Analisar Template**, o sistema extrai o Design System de verdade; você escolhe um **tipo de projeto** (Landing Page, Dashboard...), clica **Gerar** — a IA cria os componentes e páginas exigidos, um validador offline barra qualquer código fora da paleta — e clica **Exportar** para receber uma pasta Next.js pronta.

## Quick start

```powershell
# 1. Criar e ativar o ambiente virtual
python -m venv venv
.\venv\Scripts\Activate.ps1

# 2. Instalar dependências
pip install -r requirements.txt

# 3. Copiar variáveis de ambiente
copy .env.example .env

# 4. Aplicar migrations
python manage.py migrate

# 5. Carregar dados iniciais (agentes, tipos de projeto, templates de página)
python manage.py loaddata fixtures\initial_data.json
python manage.py loaddata fixtures\page_templates.json

# 6. Criar um superusuário
python manage.py createsuperuser

# 7. Rodar o servidor
python manage.py runserver
```

Acesse `http://127.0.0.1:8000/admin`.

> [!TIP]
> `USE_MOCK_AI=True` no `.env` por padrão — o sistema **não gasta nenhuma chamada de API** até você desligar isso (pelo `.env` ou pelo painel **Configuração de IA** no admin).

## Stack

- **Backend:** Python 3.13 + Django 5.x
- **Banco:** SQLite (dev) — PostgreSQL suportado via `DATABASE_URL`
- **IA:** Google Gemini (prioritário/grátis), Anthropic Claude (opcional/pago), OpenAI (opcional/pago) — multi-provedor com fallback automático
- **Interface:** Django Admin customizado (sem frontend próprio)

## Estrutura em uma linha por app

| App | Responsabilidade |
|---|---|
| `core` | Configuração global de IA (`AISettings`), editável no admin |
| `design_system` | Modelo de Design System + services offline (analyzer com agregação multi-página, converter, exporter) |
| `agents` | Agentes de IA, orquestração (`AgentManager`), validador de aderência ao Design System |
| `projects` | Projetos do usuário, componentes e páginas gerados, templates de página reutilizáveis, histórico de exportação |

## Status

MVP funcional — todas as etapas do plano original (fundação, services offline, telas no admin, agentes de IA, templates de página) estão implementadas e testadas manualmente. Ainda não há suíte de testes automatizada nem CI/CD.

## Documentação completa

A documentação detalhada (arquitetura, guia do desenvolvedor, troubleshooting, roadmap, diagramas) está em [`docs/PDGS/`](docs/PDGS/INDEX.md) — um vault Obsidian versionado junto com o código.
