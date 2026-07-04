---
tags: [design-system, pdgs]
---

# 🎨 Design System

Ver também: [[COMPONENTS]] · [[COMPONENTS#DSValidator]]

> [!info] Duas coisas diferentes com o mesmo nome
> 1. **O Design System como conceito de domínio** — o que o PDGS gerencia e gera (`DesignSystem` model). É o assunto principal deste documento.
> 2. **O "design" do Django Admin em si** — o PDGS não tem um design system próprio para sua interface; usa o tema padrão do Django Admin com pequenos acréscimos de cor via `format_html` (documentado na seção final).

## 🎨 Paleta de cores (do domínio `DesignSystem`)

Não há uma paleta fixa do PDGS — cada `DesignSystem` cadastrado define a sua própria, em JSON livre. Formato esperado:

```json
{
  "primary":   {"500": "#3b82f6"},
  "secondary": {"500": "#8b5cf6"},
  "neutral":   {"600": "#525252"}
}
```

O `DSValidator` usa as **chaves de primeiro nível** (`primary`, `secondary`, `neutral`...) como as famílias permitidas — ver [[COMPONENTS#DSValidator]].

## 🔤 Tipografia

```json
{"families": {"sans": "Inter"}, "sizes": {"base": "1rem", "lg": "1.125rem"}}
```

## 📏 Espaçamento (sistema de grid)

```json
{"sm": "0.5rem", "md": "1rem", "lg": "1.5rem"}
```

> [!warning] Gap conhecido
> Hoje o validador não força o uso exclusivo destes tokens nomeados — `p-4` (Tailwind padrão) passa mesmo que o DS só defina `p-md`. Ver [[ROADMAP]].

## 🎭 Componentes de UI gerados

Classificados em Atomic Design (`atom`, `molecule`, `organism`, `template`, `page`) — ver a lista completa em [[COMPONENTS#🎭 Componentes de Design System (o que o PDGS gera)]].

## 🌓 Temas (light/dark)

Não suportado nos Design Systems gerenciados hoje — cada `DesignSystem` é uma paleta única (sem variante dark automática).

## ♿ Acessibilidade

O `PromptBuilder` instrui explicitamente a IA a incluir estados `hover/active/disabled/focus` e atributos ARIA (ver `build_component_prompt` em [[COMPONENTS#PromptBuilder]]) — mas isso **não é verificado** pelo `DSValidator` (que audita apenas tokens de design, não acessibilidade). Há um agente `accessibility` cadastrado (`fixtures/initial_data.json`) mas ainda sem um método dedicado em `AgentManager` que o acione.

## 📱 Responsividade

Prompts pedem "mobile-first com breakpoints `sm:`/`md:`/`lg:`" — também não auditado pelo validador (mesma ressalva acima).

## 🎬 Animações e transições

Não modelado como token — fica a critério de cada geração da IA.

---

## 🖌️ Estilo visual do próprio Admin (interface do PDGS)

Cores usadas via `format_html` em `projects/admin.py` para os badges de status:

| Status | Fundo | Texto |
|---|---|---|
| Rascunho (`draft`) | `#e5e7eb` | `#374151` |
| Gerando (`generating`) | `#fef9c3` | `#854d0e` |
| Pronto (`ready`) | `#dbeafe` | `#1e40af` |
| Exportado (`exported`) | `#dcfce7` | `#166534` |

Selo de validação (`agents/services/validator.py` + `ProjectComponentAdmin`):

| Resultado | Fundo | Texto |
|---|---|---|
| ✓ Aderente | `#dcfce7` | `#166534` |
| ✗ Violações | `#fee2e2` | `#991b1b` |

Prévia de código: fundo `#0f172a`, texto `#e2e8f0` (estilo "terminal escuro").
