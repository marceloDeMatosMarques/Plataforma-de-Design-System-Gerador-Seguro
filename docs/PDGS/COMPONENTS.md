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

### PageTemplate
`projects/models.py` — template de página **reutilizável entre projetos** (não é uma página de um projeto específico — isso é `ProjectPage`, abaixo).

| Campo | Tipo | Descrição |
|---|---|---|
| `name`, `slug` | str | Ex.: "Login", "Blog Detail" |
| `template_type` | choice | `admin` / `public` / `auth` |
| `layout_type` | choice | `single` (Home, About) / `list` (Blog, Products) / `detail` (Post, Product) |
| `required_components` | JSON | Lista simples de nomes, ex.: `["Input", "Button", "Card"]` |
| `sections` | JSON | Estrutura de seções (header/main/footer + componentes de cada uma) |
| `integrations` | JSON | Ex.: `["seo", "google_analytics", "stripe"]` |
| `template_code` | text | Template base opcional que a IA adapta |
| `is_required` | bool | Se **True**, entra em **todo** projeto (ex.: login, profile, dashboard, settings, logout) |

17 templates pré-cadastrados em `fixtures/page_templates.json` — 5 obrigatórios (auth/admin) + 12 públicos (Home/About/Pricing/Contact + Blog/Product/Service/Case List+Detail).

### ProjectType / Project / ProjectComponent / ProjectPage / ProjectExport
`projects/models.py`

- **ProjectType**: `required_components` (JSON) e `default_pages` (JSON) — o "molde" de um tipo de projeto (ex.: Landing Page exige Button, Card, Hero, Features, Footer). `default_page_templates` (M2M para `PageTemplate`) — quais templates públicos entram nesse tipo de projeto (ex.: Landing Page → Home/About/Pricing/Contact).
- **Project**: liga um `ProjectType` + um `DesignSystem` + `tech_stack`. `status`: `draft → generating → ready → exported`. Campo `pages` (lista de nomes, ex.: `["Home", "About"]`) — se deixado vazio, **herda automaticamente** de `project_type.default_pages` ao salvar (`ProjectAdmin.save_model`). É só informativo — quem gera páginas de fato é o `PageGenerator`, via `ProjectPage`.
- **ProjectComponent**: componente gerado **para aquele projeto específico** (não polui o `DesignSystem` compartilhado — decisão de design para evitar conflito de `unique_together` quando dois projetos pedem "Button"). Guarda `code`, `validation` (resultado do `DSValidator`), `is_customized`.
- **ProjectPage**: página gerada para um projeto, a partir de um `PageTemplate`. Guarda `route` (ex.: `/admin/login`, `/blog/[slug]`), `generated_code`, `components_used` (M2M para `ProjectComponent`). `unique_together = [project, route]`.

  > [!warning] Por que o related_name é `generated_pages`, não `pages`
  > `Project.pages` já existe como `JSONField` (lista de nomes, só informativo). O FK de `ProjectPage.project` usa `related_name="generated_pages"` para não colidir com esse campo — `project.pages` continua sendo a lista de nomes; `project.generated_pages.all()` são as páginas de fato geradas.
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

**Extração de `palette` (cores)** — também tenta duas fontes, na ordem:
1. **Classes Tailwind reais usadas no HTML** (ex.: `bg-indigo-500`), resolvidas para hex via a paleta padrão oficial do Tailwind v3 (`_TAILWIND_PALETTE`, embutida no código). Rankeia por frequência de uso real na página; separa famílias neutras (`slate/gray/zinc/neutral/stone`) das demais para não confundir "cinza de fundo" com "cor de marca".
2. Se não achar nenhuma classe reconhecida (Bootstrap, classes semânticas), cai para o fallback anterior: hex mais frequente no CSS ligado.

> [!warning] "Primary" é frequência, não intenção de design
> A cor escolhida como `primary` é a família **mais usada em classes utilitárias** na página analisada — não há como o sistema saber qual é "a" cor da marca sem entender a intenção visual. Em sites com muitos destaques/badges de cores variadas, a cor mais frequente pode não ser a que humanamente pareceria "principal". Ajuste manualmente o `color_palette` do Design System criado se o resultado não bater com o que você esperava — é só editar 2-3 campos JSON.

```python
from design_system.services.analyzer import TemplateAnalyzer

resultado = TemplateAnalyzer(html).generate_design_system()
# {'colors': {'blue': ['text-blue-500']}, 'components': [{'name': 'Button', ...}], ...}
```

> [!warning] Limitação conhecida
> Detecção de componentes é heurística (regex sobre `class=`) — funciona bem para Bootstrap/Tailwind convencionais, mas não entende markup semântico atípico.

### MultiPageAnalyzer + discover_pages
`design_system/services/analyzer.py` · **offline, sem IA**

Agrega o sinal de **várias páginas do mesmo site** antes de decidir a paleta/tipografia/espaçamento/componentes finais — uma página só às vezes não mostra tudo que o site usa (um input só aparece em `/contato`, um card só em `/mapas`).

- `discover_pages(anchor_path, max_pages=6)` — a partir de 1 arquivo `.html`, descobre: (1) outras páginas `.html`/`.htm` na mesma pasta (templates com 1 arquivo por página, ex.: Jyotish); (2) subpastas com seu próprio `index.html` (sites baixados por rota, ex.: Astralmapa `/mapas/index.html`). Sem supor nomes de pasta — só verifica se existe `index.html` dentro. O arquivo âncora sempre entra primeiro ("home").
- `MultiPageAnalyzer(page_paths).generate_design_system()` — mesma saída de `TemplateAnalyzer`, mais a chave `pages_analyzed` (lista dos arquivos combinados). Internamente soma as **contagens brutas** de cada página (`_color_class_counts`, `_css_hex_counts`, `_spacing_class_counts`, `_spacing_css_counts`, `_font_counts`, `_component_counts`) antes de resolver a paleta/espaçamento final — por isso `TemplateAnalyzer` foi refatorado para separar "contar" de "resolver" (`_resolve_class_palette`, `_resolve_css_palette`, `_resolve_class_spacing`, `_resolve_css_spacing`, todos `@classmethod`/`@staticmethod` reaproveitáveis).

```python
from design_system.services.analyzer import discover_pages, MultiPageAnalyzer

pages = discover_pages(r"C:\...\index.html")  # ate 6 paginas
resultado = MultiPageAnalyzer(pages).generate_design_system()
# {'palette': {...}, 'pages_analyzed': [...], ...}
```

Testado no Jyotish: Button passou de 52 (1 página) para 204 ocorrências (6 páginas); fontes de 3 para 6 nomes. Testado no Portal Astral: detectou `Card` (não aparecia na home sozinha). Na tela **Analisar Template**, o checkbox **"Analisar várias páginas"** vem marcado por padrão e usa isso automaticamente.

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

Monta os prompts usados pelo `AgentManager`, sempre injetando os tokens do `DesignSystem` em JSON dentro do prompt — é isso que impede a IA de "esquecer" a paleta:

- `build_design_analysis_prompt(html)`
- `build_component_prompt(spec, level)`
- `build_page_prompt(template, components_code)` — monta o prompt de uma página completa: tokens do DS + componentes disponíveis + `sections`/`integrations` do `PageTemplate` + `template_code` opcional.
- `build_validation_prompt(code)`

### AgentManager
`agents/services/agent_manager.py` · **orquestrador central**

| Método | O que faz |
|---|---|
| `analyze_template(html)` | Chama IA para extrair um DS de um HTML |
| `generate_component(spec, atomic_level)` | Gera 1 componente + valida + retorna `{code, validation, task}` |
| `generate_project(project)` | Gera **todos** os componentes obrigatórios do `ProjectType`, salva `ProjectComponent`, atualiza `status` do projeto. **Sempre regenera** (mesmo se o componente já existir). |
| `ensure_component(project, name, atomic_level="atom")` | Gera um componente **só se ele ainda não existir** no projeto (não regenera). Usado pelo `PageGenerator` para completar componentes que uma página exige. |
| `generate_page(project, template)` | Gera o código de uma página completa a partir de um `PageTemplate` — reaproveita o agente de especialidade `component` e retorna `{code, task, components}` |

Cada chamada de IA é registrada como `AgentTask` (rastreabilidade completa: prompt, resposta, provedor, modelo, erro se houver).

### PageGenerator
`projects/services/page_generator.py` · orquestra a geração de páginas (fino — delega o trabalho pesado ao `AgentManager`)

| Método | O que faz |
|---|---|
| `applicable_templates()` | `PageTemplate` obrigatórios (`is_required=True`) + os do `project.project_type.default_page_templates`, sem duplicar |
| `generate_all_pages()` | Gera todas as páginas aplicáveis, retorna lista de `ProjectPage` |
| `generate_page(template)` | Garante os componentes que a página exige (`AgentManager.ensure_component`), pede o código (`AgentManager.generate_page`), salva/atualiza `ProjectPage` e seta `components_used` |

```python
from projects.services.page_generator import PageGenerator

paginas = PageGenerator(project).generate_all_pages()
# Numa Landing Page: 5 obrigatórias (login/logout/profile/settings/dashboard)
# + 4 públicas (Home/About/Pricing/Contact) = 9 páginas
```

Rotas conhecidas ficam num mapa fixo (`_ROUTE_MAP` em `page_generator.py`) — o que não estiver lá cai no fallback `/<slug-do-template>`.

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

`export()` escolhe entre `export_nextjs()` (stacks `nextjs`/`react`) e `export_generic()` (fallback para as demais), grava a estrutura de pastas, `package.json`, `tailwind.config`, os `.tsx` de cada `ProjectComponent`, as **páginas geradas** (`_export_pages()`), um `README.md` autogerado, e registra um `ProjectExport`.

**`_export_pages()`** converte cada `ProjectPage.route` num caminho de arquivo: `/` → `src/app/page.tsx`; `/admin/login` → `src/app/admin/login/page.tsx`; segmentos dinâmicos como `/blog/[slug]` viram pastas literais `src/app/blog/[slug]/page.tsx` (válido em Windows/Linux/Mac).

---

## 🖥️ Admin customizado (camada de apresentação)

### ProjectAdmin
`projects/admin.py` — adiciona 2 URLs customizadas via `get_urls()`:

- `<id>/generate/` → chama `AgentManager().generate_project()` (componentes) **e depois** `PageGenerator(project).generate_all_pages()` (páginas), mostra mensagem de sucesso/aviso para cada etapa.
- `<id>/export/` → chama `ProjectExporter().export()`, bloqueia se o projeto ainda não estiver `ready`/`exported`.

Também renderiza badges de status (`status_badge`) e os botões Gerar/Exportar (`actions_column`) via `format_html`. Tem inlines de `ProjectComponent` e `ProjectPage` (`ProjectPageInline`) na tela do projeto.

### ProjectComponentAdmin / ProjectPageAdmin
Mostram selo de validação (`validation_status`, só componentes), lista detalhada de violações (`violations_detail`, só componentes) e prévia do código com fundo escuro (`code_preview`, ambos).

### PageTemplateAdmin
Lista/filtra por `template_type`/`layout_type`/`is_required`; campos organizados em seções (básico / estrutura / template).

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

## 📄 Páginas geradas (o que o PDGS *monta*)

Além de componentes isolados, o PDGS gera **páginas completas** a partir de `PageTemplate` (ver seção de modelos acima). Testado numa Landing Page: 9 páginas geradas automaticamente ao clicar "Gerar" —

| Rota | Template | Obrigatória em todo projeto? |
|---|---|---|
| `/admin/login` | Login | Sim |
| `/admin/logout` | Logout | Sim |
| `/admin/profile` | Profile | Sim |
| `/admin/settings` | Settings | Sim |
| `/admin/dashboard` | Dashboard | Sim |
| `/` | Home | Só Landing Page |
| `/about` | About | Só Landing Page |
| `/pricing` | Pricing | Só Landing Page |
| `/contact` | Contact | Só Landing Page |

Cada `ProjectPage.generated_code` é exportado para `src/app/<rota>/page.tsx` (ver `ProjectExporter._export_pages()`). Templates de lista/detalhe (Blog, Product, Service, Case) existem na fixture mas **não estão associados a nenhum `ProjectType` ainda** — associe pelo admin (`ProjectType.default_page_templates`) quando criar um tipo de projeto de blog/e-commerce/portfólio.
