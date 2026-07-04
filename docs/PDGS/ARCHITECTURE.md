---
tags: [architecture, pdgs]
---

# 🏗️ Arquitetura

Ver também: [[COMPONENTS]] · [[diagrams/arquitetura-geral|Diagrama de Arquitetura]] · [[diagrams/fluxo-geracao|Fluxo de Geração]] · [[diagrams/entidade-relacionamento|Entidade-Relacionamento]]

## Visão geral

O PDGS é um **monólito Django clássico**: 4 apps, um banco relacional, e o Django Admin como única interface (sem API REST separada, sem SPA). A "inteligência" fica em `services/` dentro de cada app — os models ficam finos (dados) e os admins ficam com a lógica de acionar essas services via botões.

> [!info] Por que não tem API/frontend separado?
> Decisão consciente do escopo atual: o público é interno (o próprio desenvolvedor), então o Django Admin cobre o caso de uso sem custo extra de manter uma API + SPA. Ver [[ROADMAP]] se isso mudar.

## 📁 Estrutura de pastas

```
m3br-Seguro-Design-System/
├── manage.py
├── requirements.txt
├── .env / .env.example
├── prompt mestre.md          # especificação original do projeto
│
├── config/                   # projeto Django (settings, urls, wsgi/asgi)
│   ├── settings.py           # inclui AI_SETTINGS (ver CONFIGURATION.md)
│   ├── urls.py
│   ├── wsgi.py
│   └── asgi.py
│
├── core/                     # configuração global
│   ├── models.py             # AISettings (singleton)
│   └── admin.py              # tela "Configuração de IA"
│
├── design_system/            # domínio: Design System
│   ├── models.py             # DesignSystem, Component
│   ├── admin.py               # preview visual de cores
│   └── services/
│       ├── analyzer.py       # TemplateAnalyzer (extrai DS de HTML)
│       ├── converter.py      # BootstrapToTailwindConverter
│       └── exporter.py       # ProjectExporter (gera pasta Next.js)
│
├── agents/                   # domínio: agentes de IA
│   ├── models.py             # Agent, AgentTask
│   ├── admin.py
│   ├── services/
│   │   ├── ai_provider.py    # AIProvider (Gemini/Claude/OpenAI + mock)
│   │   ├── prompt_builder.py # PromptBuilder
│   │   ├── agent_manager.py  # AgentManager (orquestra tudo)
│   │   └── validator.py      # DSValidator (validação offline)
│   └── management/commands/
│       └── generate_project.py
│
├── projects/                  # domínio: projetos do usuário
│   ├── models.py             # ProjectType, Project, ProjectComponent, ProjectExport,
│   │                         # PageTemplate, ProjectPage
│   ├── admin.py               # botões Gerar/Exportar, badges de status
│   └── services/
│       └── page_generator.py # PageGenerator (orquestra a geração de páginas)
│
├── fixtures/
│   ├── initial_data.json     # 3 agentes + 2 tipos de projeto
│   └── page_templates.json   # 17 templates de página (5 obrigatórios + 12 públicos)
│
├── exports/                   # saída dos projetos exportados (gitignored)
├── docs/PDGS/                  # esta documentação (vault Obsidian)
└── venv/                       # ambiente virtual Python (gitignored)
```

## 🔄 Fluxo de dados (geração de um projeto)

```mermaid
sequenceDiagram
    participant U as Usuário (admin)
    participant PA as ProjectAdmin
    participant AM as AgentManager
    participant PB as PromptBuilder
    participant AI as AIProvider
    participant V as DSValidator
    participant DB as Banco de dados

    U->>PA: clica "Gerar"
    PA->>AM: generate_project(project)
    loop para cada componente obrigatório
        AM->>PB: build_component_prompt(spec)
        AM->>AI: call(prompt, task_type="component")
        AI-->>AM: código gerado (ou mock)
        AM->>V: validate(código)
        V-->>AM: violações (se houver)
        AM->>DB: salva ProjectComponent + validation
    end
    AM-->>PA: resumo (gerados, all_valid)
    PA-->>U: mensagem de sucesso/aviso

    U->>PA: clica "Exportar"
    PA->>DB: lê ProjectComponent (project)
    PA->>PA: ProjectExporter.export()
    PA->>DB: cria ProjectExport, atualiza status
```

Ver a versão detalhada em [[diagrams/fluxo-geracao]].

## 🧩 Módulos e responsabilidades

| Módulo | Responsabilidade | Detalhe |
|---|---|---|
| `core.AISettings` | Config de IA editável no admin (singleton) | [[COMPONENTS#AISettings]] |
| `design_system.DesignSystem` | Tokens de design (cores/tipografia/espaçamento) | [[COMPONENTS#DesignSystem]] |
| `design_system.Component` | Componente-base (template) de um Design System | [[COMPONENTS#Component]] |
| `agents.Agent` / `AgentTask` | Config de cada agente + histórico de execuções | [[COMPONENTS#Agent-e-AgentTask]] |
| `agents.AIProvider` | Roteamento entre provedores de IA + mock | [[COMPONENTS#AIProvider]] |
| `agents.PromptBuilder` | Monta prompts injetando os tokens do DS | [[COMPONENTS#PromptBuilder]] |
| `agents.AgentManager` | Orquestra: prompt → IA → validação → persistência | [[COMPONENTS#AgentManager]] |
| `agents.DSValidator` | Valida código gerado contra o DS (offline, regex) | [[COMPONENTS#DSValidator]] |
| `projects.Project` | Projeto do usuário, liga DS + tipo + stack | [[COMPONENTS#Project]] |
| `projects.ProjectComponent` | Componente gerado **para aquele projeto** | [[COMPONENTS#ProjectComponent]] |
| `projects.PageTemplate` / `ProjectPage` | Molde de página reutilizável / página gerada para um projeto | [[COMPONENTS#PageTemplate]] |
| `projects.PageGenerator` | Orquestra a geração de páginas (garante componentes → gera página → persiste) | [[COMPONENTS#PageGenerator]] |
| `design_system.ProjectExporter` | Monta a pasta final exportável (componentes + páginas) | [[COMPONENTS#ProjectExporter]] |

## 🔌 Integrações externas

| Provedor | Uso | Obrigatório? |
|---|---|---|
| Google Gemini | Análise/conversão + fallback geral | Não (recomendado — grátis) |
| Anthropic Claude (`claude-sonnet-4-6`) | Tarefas críticas: gerar/validar componentes | Não |
| OpenAI | Alternativa ao Claude | Não |

Nenhuma chamada externa é feita se `USE_MOCK_AI=True` (padrão). Ver [[CONFIGURATION]].

## 🗄️ Banco de dados

SQLite em desenvolvimento (`db.sqlite3`, gitignored). PostgreSQL suportado em produção via `DATABASE_URL` (parsing manual em `config/settings.py`, sem dependência de `dj-database-url`). Ver o diagrama de entidades em [[diagrams/entidade-relacionamento]].

## 📡 APIs e comunicação

Não há API REST. A "API" do sistema é o conjunto de funções Python documentado em [[API]] — usadas pelo admin (`projects/admin.py`) e pelo management command `generate_project`.

## 🎨 Padrões arquiteturais utilizados

- **Django Admin como camada de apresentação** — views customizadas via `ModelAdmin.get_urls()` (padrão suportado oficialmente pelo Django, não é hack).
- **Service layer** — toda lógica de negócio fica em `*/services/*.py`, nunca dentro de `models.py` ou `admin.py` (que só chamam as services).
- **Strategy/fallback** — `AIProvider` implementa um roteamento de estratégias (Gemini vs. Claude vs. OpenAI vs. mock) por trás de uma interface única (`.call()`).
- **Singleton via `pk=1` forçado** — `AISettings.save()` sempre grava na linha 1; é o padrão mais simples em Django para "configuração única" sem dependências extras.
