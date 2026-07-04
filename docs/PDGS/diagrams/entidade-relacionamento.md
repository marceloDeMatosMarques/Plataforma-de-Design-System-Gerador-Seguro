---
tags: [diagram, er]
---

# Entidade-Relacionamento

Voltar para [[ARCHITECTURE]]

```mermaid
erDiagram
    DesignSystem ||--o{ Component : "possui"
    DesignSystem ||--o{ Project : "usado por"
    ProjectType ||--o{ Project : "define tipo"
    ProjectType }o--o{ PageTemplate : "default_page_templates"
    Project ||--o{ ProjectComponent : "gera"
    Project ||--o{ ProjectPage : "generated_pages"
    Project ||--o{ ProjectExport : "histórico"
    Project ||--o{ AgentTask : "rastreia"
    Component ||--o{ ProjectComponent : "opcional: base_component"
    PageTemplate ||--o{ ProjectPage : "template base"
    ProjectComponent }o--o{ ProjectPage : "components_used"
    Agent ||--o{ AgentTask : "executa"

    DesignSystem {
        uuid id PK
        string name
        string version
        json color_palette
        json typography
        json spacing
        string framework
        bool is_public
    }
    Component {
        int id PK
        string name
        string atomic_level
        text code
        json props
    }
    ProjectType {
        int id PK
        string name
        json required_components
        json default_pages
    }
    Project {
        uuid id PK
        string name
        string slug
        string tech_stack
        string status
        string export_path
    }
    ProjectComponent {
        int id PK
        string name
        string atomic_level
        text code
        json validation
        bool is_customized
    }
    ProjectExport {
        int id PK
        string tech_stack
        string export_path
        bool succeeded
    }
    PageTemplate {
        int id PK
        string name
        string template_type
        string layout_type
        json required_components
        json sections
        json integrations
        bool is_required
    }
    ProjectPage {
        int id PK
        string route
        text generated_code
        json custom_styles
    }
    Agent {
        int id PK
        string name
        string specialty
        string provider
        string model
        float temperature
    }
    AgentTask {
        int id PK
        string task_type
        string status
        string provider_used
        string model_used
        json output_data
    }
```

> [!note] Sobre `AISettings`
> Não aparece no diagrama por ser uma tabela de configuração singleton (`pk=1` fixo), sem relacionamentos com as demais entidades.
