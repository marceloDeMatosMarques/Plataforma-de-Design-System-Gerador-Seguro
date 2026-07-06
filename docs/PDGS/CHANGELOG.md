---
tags: [changelog, pdgs]
---

# 📝 Changelog

Ver também: [[ROADMAP]]

Formato baseado em [Keep a Changelog](https://keepachangelog.com/). Este projeto ainda não tem tags de versão publicadas (sem repositório git próprio — ver [[TROUBLESHOOTING]]); as entradas abaixo refletem o histórico real de construção, em ordem cronológica.

## [Unreleased]

### Added
- **Agregação de múltiplas páginas** na análise de template: `discover_pages()` (acha páginas irmãs na mesma pasta + subpastas com `index.html` próprio, até 6 no total) e `MultiPageAnalyzer` (soma contagens brutas de cores/fontes/espaçamento/componentes de todas antes de decidir o resultado final). `TemplateAnalyzer` refatorado para separar "contar" de "resolver" (métodos `_resolve_*` reaproveitáveis). Checkbox "Analisar várias páginas" na tela, marcado por padrão. Testado: Jyotish (Button 52→204 ocorrências, fontes 3→6) e Portal Astral (detectou `Card` que não aparecia sozinho na home). Zero regressão nos casos de página única (testado antes/depois da refatoração).
- **Extração de cores por classe Tailwind real** (`TemplateAnalyzer._palette_from_classes`): antes de minerar hex do CSS compilado, tenta resolver classes utilitárias reais usadas no HTML (ex.: `bg-indigo-500`) via a paleta padrão oficial do Tailwind v3 embutida no código (`_TAILWIND_PALETTE`). Rankeia por frequência real de uso, separando famílias neutras de "cor de marca". Cai no fallback anterior (mineração de hex do CSS) só quando não há classes reconhecidas — mantém compatibilidade com Bootstrap/templates semânticos (testado: Jyotish continua `#75429c`/`#ee8722` sem mudança). Descoberto ao testar contra uma extração real do `vibe-Downloader-designer` (site próprio do usuário, Portal Astral).
- Filtro de fontes genéricas ampliado: `ui-sans-serif`, `ui-serif`, `ui-monospace`, `ui-rounded` (fallbacks que o próprio Tailwind injeta em toda declaração de fonte) não vazam mais para a lista de "fontes encontradas".
- **Sistema de templates de páginas reutilizáveis** (feature completa, a pedido do usuário):
  - Novos models `PageTemplate` (template reutilizável entre projetos: nome, tipo admin/public/auth, layout single/list/detail, componentes exigidos, seções, integrações) e `ProjectPage` (página gerada para um projeto específico, `related_name="generated_pages"` para não colidir com o `Project.pages` já existente).
  - `ProjectType.default_page_templates` (M2M) — associa templates públicos a cada tipo de projeto.
  - `AgentManager.ensure_component()` (gera um componente só se faltar, sem regenerar os existentes) e `AgentManager.generate_page()` (gera o código de uma página completa).
  - `PromptBuilder.build_page_prompt()` — injeta tokens do DS + componentes disponíveis + seções/integrações do template.
  - Novo service `projects/services/page_generator.py::PageGenerator` — orquestra tudo (templates obrigatórios + os do tipo de projeto → garante componentes → gera página → persiste).
  - `ProjectExporter._export_pages()` — grava cada página em `src/app/<rota>/page.tsx` (raiz vira `src/app/page.tsx`; rotas dinâmicas como `/blog/[slug]` viram pastas literais).
  - Botão "Gerar" no admin agora gera componentes **e** páginas numa tacada só.
  - `fixtures/page_templates.json`: 17 templates — 5 obrigatórios (Login/Logout/Profile/Settings/Dashboard) + 12 públicos (Home/About/Pricing/Contact + Blog/Product/Service/Case List+Detail). Os 4 primeiros públicos foram associados à Landing Page existente.
  - Testado numa Landing Page real via admin (test.Client): 9 páginas geradas e exportadas corretamente, incluindo rota dinâmica.

### Fixed
- **Campo `pages` do Projeto sem exemplo e nunca preenchido**: o admin mostrava uma caixa JSON vazia sem indicação do formato. Agora tem `help_text` com exemplo e, se deixado em branco, **herda automaticamente** de `project_type.default_pages` ao salvar (`ProjectAdmin.save_model`). Documentado também que o campo é hoje só informativo (nenhum service gera páginas de fato — ver [[ROADMAP]]).
- **Bug real encontrado pelo usuário**: paleta de cores e fontes ficavam vazias ao clicar "Criar Design System" (apareciam corretamente na tela de análise, mas somiam na criação). Causa: reenvio do formulário com o HTML já preenchido fazia a view pular a releitura do arquivo/CSS. Corrigido: a view sempre relê o arquivo do disco quando há um caminho informado. Ver [[TROUBLESHOOTING#✅ Problema (RESOLVIDO): paleta/fontes somem ao clicar "Criar Design System"]].

### Added
- Documentação completa do projeto em Obsidian Flavored Markdown (`docs/PDGS/`).
- **Tela "Analisar Template"** no admin (Design Systems → botão "Analisar Template"): cola HTML ou aponta um arquivo `.html`, extrai fontes/espaçamentos/componentes e cria um `DesignSystem`.
- **Navegador de arquivos** na tela de análise (botão "📁 Procurar arquivo…"): navega na máquina local e escolhe o `.html` sem digitar o caminho.
- **Extração de cores/fontes do CSS**: ao informar o caminho do arquivo, o `TemplateAnalyzer` lê os CSS ligados (ignorando CSS de biblioteca), filtra fontes de ícone e monta uma paleta primary/secondary/neutral por frequência. Faz templates Bootstrap virarem um Design System com cores reais.
- **Extração de espaçamentos do CSS** (`_spacing_from_css`): quando o template não usa classes utilitárias (`p-3`, `mt-4`) — comum em templates com classes semânticas próprias, como o Jyotish — o analisador extrai os valores de `padding`/`margin` mais frequentes do CSS ligado e monta uma escala nomeada (`xs` a `4xl`). A análise por classe continua tentada primeiro; a leitura do CSS é o fallback.
- **Painel "Situação atual"** na Configuração de IA: mostra quais provedores têm chave (com prévia mascarada `AIza…1234`), qual seria usado agora, e um aviso claro quando o modo de teste está ligado.
- Botão **"↻ Recarregar chaves do .env"** na Configuração de IA (`AISettings.reload_from_env()`).

### Changed
- `requirements.txt`: removida a dependência `lxml` (nunca usada no código; causava erro de compilação C no Windows). O BeautifulSoup usa o parser nativo `html.parser`.

### Docs
- `CONFIGURATION.md`: esclarecido que o `.env` só semeia a config uma vez e que o painel não reescreve o `.env` (comportamento que causava confusão).
- `USER-GUIDE.md`: explicado o que o botão "Pesquisar" faz (só filtra registros), como usar a tela Analisar Template, e como os 4 modelos do módulo Projects se encaixam.
- `DEVELOPER-GUIDE.md` / `TROUBLESHOOTING.md`: adicionados requisitos de sistema do Windows e o erro do `lxml`/Build Tools.

## [0.4.0] — 2026-07-04 — Etapa 4: Agentes de IA + pipeline completo

### Added
- `agents/services/prompt_builder.py` — `PromptBuilder` (prompts de análise, geração de componente e validação).
- `agents/services/agent_manager.py` — `AgentManager` (orquestração completa: prompt → IA → validação → persistência).
- `design_system/services/exporter.py` — `ProjectExporter` (exportação Next.js + fallback genérico).
- `fixtures/initial_data.json` — 3 agentes e 2 tipos de projeto pré-cadastrados.
- Management command `generate_project <slug> [--export]`.

### Verified
- Pipeline completo testado no modo mock: 5 componentes gerados, todos válidos, exportados com sucesso.

## [0.3.0] — Etapa 3: Telas no admin

### Added
- `projects/admin.py` reescrito: botões **Gerar**/**Exportar** via `get_urls()`, badges de status coloridos, selo de validação por componente, detalhe visual de violações, prévia de código.

### Verified
- Fluxo dirigido via `django.test.Client`: gerar → `ready`, exportar → `exported`, páginas 200.

## [0.2.0] — Etapa 2: Services offline

### Added
- `design_system/services/analyzer.py` — `TemplateAnalyzer`.
- `design_system/services/converter.py` — `BootstrapToTailwindConverter`.
- `agents/services/validator.py` — `DSValidator` (validação real: valores arbitrários, hex hardcoded, cores fora da paleta).

### Verified
- Testes manuais positivos e negativos do validador.

## [0.1.1] — Ajuste de configuração de IA

### Changed
- Modelo Claude padrão alterado para `claude-sonnet-4-6` (escolha explícita do usuário).
- Adicionado painel **Configuração de IA** no admin (`core.AISettings`, singleton) — chaves mascaradas, help_text explicativo, prioridade sobre `.env`.

## [0.1.0] — Etapa 1: Fundação Django + models

### Added
- Estrutura Django inicial: `config/`, `core/`, `design_system/`, `agents/`, `projects/`.
- Models: `DesignSystem`, `Component`, `Agent`, `AgentTask`, `ProjectType`, `Project`, `ProjectComponent`, `ProjectExport`.
- `agents/services/ai_provider.py` — `AIProvider` multi-provedor (Gemini prioritário, Claude/OpenAI opcionais) com modo mock.
- Correções sobre a especificação original (`prompt mestre.md`): `JSONField` nativo do Django (não o de `django.contrib.postgres`, incompatível com SQLite); modelo Claude atualizado (a especificação original citava `claude-3-5-sonnet-20241022`, defasado).
- Decisão de modelagem: `ProjectComponent` como entidade própria (ligada a `Project`), em vez de salvar componentes gerados dentro do `DesignSystem` compartilhado — evita conflito de `unique_together` entre projetos diferentes.

### Verified
- `manage.py check` e `migrate` sem erros; `AIProvider` respondendo em modo mock.
