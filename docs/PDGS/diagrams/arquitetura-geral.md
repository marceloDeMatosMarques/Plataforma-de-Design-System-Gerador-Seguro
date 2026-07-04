---
tags: [diagram, architecture]
---

# Diagrama de Arquitetura Geral

Voltar para [[ARCHITECTURE]]

```mermaid
graph TD
    subgraph Interface
        ADM[Django Admin]
    end

    subgraph core["core (config global)"]
        AIS[AISettings]
    end

    subgraph ds["design_system"]
        DS[DesignSystem]
        CMP[Component]
        ANL[TemplateAnalyzer]
        CNV[BootstrapToTailwindConverter]
        EXP[ProjectExporter]
    end

    subgraph ag["agents"]
        AGT[Agent]
        TASK[AgentTask]
        PROV[AIProvider]
        PB[PromptBuilder]
        MGR[AgentManager]
        VAL[DSValidator]
    end

    subgraph proj["projects"]
        PT[ProjectType]
        PJ[Project]
        PC[ProjectComponent]
        PE[ProjectExport]
    end

    subgraph external["Provedores externos"]
        GEM[(Google Gemini)]
        CLA[(Anthropic Claude)]
        OAI[(OpenAI)]
    end

    ADM -->|botão Gerar| MGR
    ADM -->|botão Exportar| EXP
    AIS -.config.-> PROV
    MGR --> PB
    MGR --> PROV
    MGR --> VAL
    MGR --> AGT
    MGR --> TASK
    MGR --> PC
    PB -.injeta tokens.-> DS
    VAL -.lê paleta/spacing.-> DS
    PROV -->|se mock=False| GEM
    PROV -->|se mock=False| CLA
    PROV -->|se mock=False| OAI
    PJ --> PT
    PJ --> DS
    PJ --> PC
    EXP --> PE
    EXP -.lê.-> PC
    EXP -.lê tokens.-> DS
    ANL -.offline, sem IA.-> DS
    CNV -.offline, sem IA.-> DS
```

**Legenda de estilo:** linhas pontilhadas indicam dependência de leitura/configuração; linhas sólidas indicam chamada de ação.
