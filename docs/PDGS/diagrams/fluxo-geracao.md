---
tags: [diagram, flow]
---

# Fluxo de Geração e Exportação de um Projeto

Voltar para [[ARCHITECTURE]]

```mermaid
flowchart TD
    A[Usuário abre o Projeto no Admin] --> B{Status atual}
    B -->|draft| C[Clica em Gerar]
    C --> D[AgentManager.generate_project]
    D --> E[status = generating]
    E --> F{Para cada componente\nem required_components}
    F --> G[PromptBuilder monta prompt\ncom tokens do Design System]
    G --> H[AIProvider.call]
    H --> I{USE_MOCK_AI?}
    I -->|Sim| J[Retorna texto simulado]
    I -->|Não| K[Chama Gemini / Claude / OpenAI\ncom fallback automático]
    J --> L[Extrai código do bloco ```tsx]
    K --> L
    L --> M[DSValidator.validate]
    M --> N[Salva ProjectComponent\n+ resultado da validação]
    N --> O{Mais componentes?}
    O -->|Sim| F
    O -->|Não| P[status = ready]
    P --> Q[Admin mostra selo:\n✓ Aderente ou ✗ N violações]
    Q --> R[Usuário clica em Exportar]
    R --> S[ProjectExporter.export]
    S --> T[Cria pasta em exports/slug/]
    T --> U[Escreve package.json,\ntailwind.config, componentes .tsx]
    U --> V[Cria ProjectExport\nstatus = exported]
```
