---
tags: [components, pdgs]
---

# 🧩 Componentes do Sistema

Ver também: [[ARCHITECTURE]] · [[API]]

> [!info] Duas categorias de "componente" neste documento
> 1. **Componentes de software** — os models e services Django que formam o PDGS (a maioria deste arquivo).
> 2. **Componentes de Design System** — os elementos de UI (Button, Card, Hero...) que o PDGS **gera** para os projetos dos usuários (seção final).

---

## 📦 Modelos (dados)

### AISettings
`core/models.py` · Singleton (sempre `pk=1`)

| Campo | Tipo | Descrição |
|---|---|---|
| `use_mock` | bool | Liga/desliga chamadas reais de IA |
| `gemini_api_key` / `gemini_model` | str | Chave e modelo do Gemini (mascarada no admin) |
| `claude_api_key` / `claude_model` | str | Chave e modelo do Claude (padrão `claude-sonnet-4-6`) |
| `openai_api_key` / `openai_model` | str | Chave e modelo do OpenAI |

**Métodos:** `AISettings.load()` (retorna/cria a linha única, semeada do `.env` na primeira vez) · `.as_config()` (formata para o `AIProvider`).

### DesignSystem
`design_system/models.py`

| Campo | Tipo | Descrição |
|---|---|---|
| `id` | UUID | PK |
| `name`, `version` | str | Identificação |
| `color_palette` | JSON | Ex.: `{"primary": {"500": "#3b82f6"}}` |
| `typography` | JSON | Ex.: `{"families": {"sans": "Inter"}, "sizes": {...}}` |
| `spacing` | JSON | Ex.: `{"sm": "0.5rem", "md": "1rem"}` |
| `framework` | choice | `tailwind` ou `bootstrap` |
| `is_public` | bool | — |

**Método:** `export_config()` → dict no formato `tailwind.config.js` (`theme.extend`).

### Component
`design_system/models.py` — componente-**base** (template), pertence a um `DesignSystem`. `unique_together = [design_system, name]`.

### Agent / AgentTask
`agents/models.py`

- **Agent**: nome, especialidade (`design`/`component`/`layout`/`accessibility`/`performance`), provedor (`auto`/`gemini`/`claude`/`openai`), modelo, temperatura, `max_tokens`.
- **AgentTask**: histórico de cada chamada — `status` (`pending→processing→completed/failed`), `provider_used`, `model_used`, `input_data`/`output_data` (JSON), `error_message`.

### ProjectType / Project / ProjectComponent / ProjectExport
`projects/models.py`

- **ProjectType**: `required_components` (JSON) e `default_pages` (JSON) — o "molde" de um tipo de projeto (ex.: Landing Page exige Button, Card, Hero, Features, Footer).
- **Project**: liga um `ProjectType` + um `DesignSystem` + `tech_stack`. `status`: `draft → generating → ready → exported`. Campo `pages` (lista de nomes, ex.: `["Home", "About"]`) — se deixado vazio, **herda automaticamente** de `project_type.default_pages` ao salvar (`ProjectAdmin.save_model`).

> [!warning] `pages` é só informativo hoje
> Nenhum service lê `Project.pages` para gerar arquivos de página de fato — só os `required_components` do `ProjectType` são gerados/exportados. Ver [[ROADMAP]].
- **ProjectComponent**: componente gerado **para aquele projeto específico** (não polui o `DesignSystem` compartilhado — decisão de design para evitar conflito de `unique_together` quando dois projetos pedem "Button"). Guarda `code`, `validation` (resultado do `DSValidator`), `is_customized`.
- **ProjectExport**: log de cada exportação (`tech_stack`, `export_path`, `succeeded`).

---

## ⚙️ Services (lógica de negócio)

### TemplateAnalyzer
`design_system/services/analyzer.py` · **offline, sem IA**

| | |
|---|---|
| **Entrada** | `html_content: str`, opcional `base_path: str` (pasta do arquivo — lê os CSS ligados) |
| **Saída** | `generate_design_system() -> dict` com `colors`, `palette`, `found_colors`, `spacing`, `typography`, `components` |
| **Dependências** | BeautifulSoup + regex |

**Extração de `spacing`** — tenta duas fontes, na ordem:
1. Classes utilitárias no HTML (`p-3`, `mt-4`, estilo Tailwind/Bootstrap-utility).
2. Se não achar nada (templates com classes semânticas próprias, como `hs_header_wrapper`), extrai os valores de `padding`/`margin` mais frequentes dos **CSS ligados** e monta uma escala nomeada (`xs`, `sm`, `md`, `lg`, `xl`, `2xl`, `3xl`, `4xl`).

```python
from design_system.services.analyzer import TemplateAnalyzer

resultado = TemplateAnalyzer(html).generate_design_system()
# {'colors': {'blue': ['text-blue-500']}, 'components': [{'name': 'Button', ...}], ...}
```

> [!warning] Limitação conhecida
> Detecção de componentes é heurística (regex sobre `class=`) — funciona bem para Bootstrap/Tailwind convencionais, mas não entende markup semântico atípico.

### BootstrapToTailwindConverter
`design_system/services/converter.py` · **offline, sem IA**

Converte classes via tabela estática (`MAPPING`). Classes sem mapeamento são preservadas.

```python
from design_system.services.converter import BootstrapToTailwindConverter

html = BootstrapToTailwindConverter().convert('<a class="btn btn-primary">X</a>')
# '<a class="px-4 py-2 rounded ... bg-primary-500 text-white hover:bg-primary-600">X</a>'
```

**Relacionado:** [[TROUBLESHOOTING]] — cobertura de `col-md-*` é limitada a entradas explícitas.

### AIProvider
`agents/services/ai_provider.py` · **coração do multi-provedor**

| Método | Descrição |
|---|---|
| `call(prompt, task_type, provider="auto", model="", temperature=0.7, max_tokens=4000)` | Roteia para o provedor certo; levanta `AIProviderError` se todos falharem |
| `has_gemini` / `has_claude` / `has_openai` | Propriedades de disponibilidade (chave configurada) |

**Ordem de fallback (`provider="auto"`):** tarefas críticas (`component`, `validation`) preferem Claude → OpenAI; depois sempre tenta Gemini; qualquer provedor com chave disponível entra como rede de segurança.

**Config lida em cascata:** parâmetro explícito → `core.AISettings` (admin) → `settings.AI_SETTINGS` (`.env`).

**Modo mock:** retorna respostas simuladas e determinísticas por `task_type` (ver `_mock()`), sem nenhuma chamada de rede.

### PromptBuilder
`agents/services/prompt_builder.py`

Monta os 3 prompts usados pelo `AgentManager`, sempre injetando os tokens do `DesignSystem` em JSON dentro do prompt — é isso que impede a IA de "esquecer" a paleta:

- `build_design_analysis_prompt(html)`
- `build_component_prompt(spec, level)`
- `build_validation_prompt(code)`

### AgentManager
`agents/services/agent_manager.py` · **orquestrador central**

| Método | O que faz |
|---|---|
| `analyze_template(html)` | Chama IA para extrair um DS de um HTML |
| `generate_component(spec, atomic_level)` | Gera 1 componente + valida + retorna `{code, validation, task}` |
| `generate_project(project)` | Gera **todos** os componentes obrigatórios do `ProjectType`, salva `ProjectComponent`, atualiza `status` do projeto |

Cada chamada de IA é registrada como `AgentTask` (rastreabilidade completa: prompt, resposta, provedor, modelo, erro se houver).

### DSValidator
`agents/services/validator.py` · **o "Seguro" do PDGS — offline, determinístico**

```python
from agents.services.validator import DSValidator

resultado = DSValidator(design_system).validate(codigo)
# {'is_valid': False, 'violations': [...], 'summary': '4 violação(ões) encontrada(s).'}
```

Detecta 3 classes de violação:

| Tipo | Exemplo detectado | Regra |
|---|---|---|
| `arbitrary` | `p-[20px]`, `bg-[#123456]` | Qualquer utilitário Tailwind com valor entre `[...]` |
| `hex` | `#3b82f6` | Qualquer cor hexadecimal hardcoded no código |
| `color` | `text-blue-500` | Família de cor Tailwind que **não está** na paleta do DS |

> [!warning] Não cobre ainda
> Espaçamentos numéricos padrão (`p-4`, `m-6`) são aceitos mesmo que o DS use apenas tokens nomeados (`p-md`). Ver [[ROADMAP]].

### ProjectExporter
`design_system/services/exporter.py`

`export()` escolhe entre `export_nextjs()` (stacks `nextjs`/`react`) e `export_generic()` (fallback para as demais), grava a estrutura de pastas, `package.json`, `tailwind.config`, os `.tsx` de cada `ProjectComponent`, um `README.md` autogerado, e registra um `ProjectExport`.

---

## 🖥️ Admin customizado (camada de apresentação)

### ProjectAdmin
`projects/admin.py` — adiciona 2 URLs customizadas via `get_urls()`:

- `<id>/generate/` → chama `AgentManager().generate_project()`, mostra mensagem de sucesso/aviso.
- `<id>/export/` → chama `ProjectExporter().export()`, bloqueia se o projeto ainda não estiver `ready`/`exported`.

Também renderiza badges de status (`status_badge`) e os botões Gerar/Exportar (`actions_column`) via `format_html`.

### ProjectComponentAdmin
Mostra selo de validação (`validation_status`), lista detalhada de violações (`violations_detail`) e prévia do código com fundo escuro (`code_preview`).

### AISettingsAdmin
`core/admin.py` — força singleton (`has_add_permission` bloqueia 2º registro, `has_delete_permission` sempre `False`), mascara as 3 chaves de API com `PasswordInput`, e organiza campos em seções com `description` explicativa.

---

## 🎭 Componentes de Design System (o que o PDGS *gera*)

Estes não são classes Python — são os componentes React/Tailwind que a IA produz, seguindo Atomic Design:

| Nível | Exemplos gerados pelos `ProjectType` cadastrados |
|---|---|
| `atom` | Button, Input |
| `molecule` | Card, Table |
| `organism` | Navbar, Sidebar, Hero, Features, Footer |

Cada um nasce como `ProjectComponent.code` (TSX), passa pelo `DSValidator`, e é exportado para `src/components/<nivel>s/<Nome>.tsx`. Ver exemplo real do fluxo em [[diagrams/fluxo-geracao]].
