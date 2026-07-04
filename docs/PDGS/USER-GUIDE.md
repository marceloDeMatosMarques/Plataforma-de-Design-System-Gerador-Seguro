---
tags: [user-guide, pdgs]
---

# 👤 Guia do Usuário

Ver também: [[CONFIGURATION]] · [[TROUBLESHOOTING]]

> [!info] Quem é "o usuário" aqui?
> Não há usuário final de um produto público — este guia é para **quem opera o PDGS pelo Django Admin** (hoje, o próprio desenvolvedor). Se um dia houver múltiplos operadores, crie contas via **Admin → Usuários**.

## 🚀 Como começar a usar

1. Acesse `http://127.0.0.1:8000/admin` e faça login.
2. Confira a **Configuração de IA** — decida se vai usar o modo mock (grátis, sem IA real) ou uma chave de verdade.
3. Cadastre um **Design System** (cores, tipografia, espaçamentos).
4. Crie um **Projeto**, escolhendo o Design System e um **Tipo de Projeto** (ex.: Landing Page).
5. Clique **Gerar** → depois **Exportar**.

## 📱 Interface e navegação

O admin tem 4 seções principais (uma por app):

| Seção no menu | Para quê |
|---|---|
| **Core** | Configuração de IA |
| **Design system** | Design Systems e Componentes-base |
| **Agents** | Agentes de IA e histórico de execuções (`AgentTask`) |
| **Projects** | Tipos de projeto, Projetos, Componentes gerados, Histórico de exportação |

## ✨ Como usar cada funcionalidade

### 1. Configurar a IA

Admin → **Configuração de IA**.

> [!tip] Comece com o modo mock ligado
> Assim você testa todo o fluxo (gerar, validar, exportar) sem gastar nenhuma chamada de API. Só desligue quando quiser componentes de verdade.

Para usar de verdade: cole a chave do **Gemini** (grátis, prioritário) em "Google Gemini · Chave de API", desligue "Modo de teste", e salve.

### 2. Cadastrar um Design System

Admin → **Design Systems → Adicionar**. Preencha:
- `name`, `version`
- `color_palette` (JSON) — ex.: `{"primary": {"500": "#3b82f6"}, "neutral": {"600": "#525252"}}`
- `typography` (JSON) — ex.: `{"families": {"sans": "Inter"}, "sizes": {"base": "1rem"}}`
- `spacing` (JSON) — ex.: `{"sm": "0.5rem", "md": "1rem", "lg": "1.5rem"}`

> [!example] Preview visual
> Depois de salvar, a lista de Design Systems mostra um preview colorido da paleta (quadradinhos com a cor de cada família).

### 2b. Importar/analisar um template existente

Admin → **Design Systems** → botão **"Analisar Template"** (no topo direito da lista, ao lado de "Adicionar").

> [!info] É isto que você procurava no botão "Pesquisar"
> O botão **Pesquisar** do admin **não importa template** — ele só filtra registros já cadastrados pelo nome (é a busca padrão do Django). Para entrar com um template de verdade, use a tela **Analisar Template**.

Na tela, você:
1. Informa o **caminho de um arquivo `.html`** — use o botão **"📁 Procurar arquivo…"** para navegar na sua máquina e escolher o arquivo (não precisa digitar o caminho). Ou cole o HTML direto.
2. Clica **Analisar** — o sistema mostra as fontes, a paleta de cores (com amostras visuais), os espaçamentos e a lista de componentes.
3. (Opcional) Clica **Criar Design System** — cria um Design System já com fontes, **paleta de cores** e componentes.

> [!tip] Informe o CAMINHO do arquivo (não cole só o HTML)
> Quando você informa o caminho de um arquivo, o sistema **lê também os arquivos CSS ligados** — é lá que templates Bootstrap guardam as cores e fontes da marca. Assim a paleta vem preenchida automaticamente (testado no Jyotish: extraiu o roxo `#75429c`, o laranja `#ee8722` e a fonte Roboto). Se você **colar só o HTML**, sem CSS, a extração de cores fica limitada.

> [!example] Seus templates de exemplo
> - **Jyotish / Fervor / Palun** (Bootstrap) → aponte o `index.html` (página completa) → extrai componentes, fontes **e cores** do CSS. Ajuste os tons depois se quiser.
> - **Dashforge** (Next.js + Tailwind) → é código-fonte de projeto, não um `.html` único; a análise se aplica melhor a arquivos `.html` individuais.

### 3. Criar um Projeto

Admin → **Projects → Projetos → Adicionar**. Escolha o `project_type` (isso define quais componentes serão gerados automaticamente), o `design_system`, e a `tech_stack` (`nextjs`, `react`, `django` ou `flask` — hoje só `nextjs`/`react` têm exportador dedicado).

### 4. Gerar os componentes e as páginas

Na tela do projeto (ou na listagem), clique **Gerar**. O sistema faz duas coisas em sequência:

1. **Componentes**: cria um `ProjectComponent` para cada item de `required_components` do tipo escolhido, valida cada um contra o Design System, e mostra quantos foram gerados e se **todos são aderentes**.
2. **Páginas**: gera as páginas aplicáveis — as **obrigatórias** (Login, Logout, Profile, Settings, Dashboard, que entram em **todo** projeto) mais as do **tipo de projeto** (ex.: Home/About/Pricing/Contact numa Landing Page). Cada página vira um `ProjectPage`, na aba "Páginas Geradas" da tela do projeto.

> [!example] Numa Landing Page
> O clique em Gerar produz **9 páginas**: 5 obrigatórias + 4 públicas (Home, About, Pricing, Contact). Componentes que faltarem para montar essas páginas (ex.: Avatar, Chart, Tabs) são gerados automaticamente, sem regenerar os que já existem.

> [!warning] Se aparecer "violações"
> Abra o componente na lista de **Componentes de Projeto** — a seção "Detalhe das violações" mostra exatamente qual token causou o problema (ex.: `text-blue-500` fora da paleta).

### 5. Exportar

Com o projeto em status **Pronto**, clique **Exportar**. A pasta final aparece em `exports/<slug-do-projeto>/`, pronta para `npm install && npm run dev`. As páginas viram arquivos em `src/app/<rota>/page.tsx` (ex.: `src/app/admin/login/page.tsx`, `src/app/page.tsx` para a Home).

## 📦 Os módulos em "Projects" (como funcionam hoje)

Na seção **Projects** do admin você vê estes itens. Eles se encaixam assim:

| Módulo | O que é | Você mexe? |
|---|---|---|
| **Tipos de projeto** (`ProjectType`) | O "molde": define quais componentes serão gerados (`required_components`) e quais templates de página públicos entram (`default_page_templates`). Ex.: *Landing Page* exige Button, Card, Hero, Features, Footer + templates Home/About/Pricing/Contact. Já vêm 2 cadastrados via fixtures. | Raramente — só para criar um novo tipo de molde, ou associar templates de página |
| **Templates de Página** (`PageTemplate`) | O "molde" de uma página (rota, componentes exigidos, seções, integrações). 17 já vêm cadastrados: 5 **obrigatórios** (entram em todo projeto — Login, Logout, Profile, Settings, Dashboard) + 12 públicos (Home/About/Pricing/Contact + Blog/Product/Service/Case). | Raramente — para criar um tipo de página novo, ou associar os de lista/detalhe (Blog, Product, Service, Case) a um `ProjectType` |
| **Projetos** (`Project`) | Um projeto seu de verdade. Junta **um Tipo** + **um Design System** + a stack (`nextjs`, etc.). Tem o status (`draft → ready → exported`). É aqui que ficam os botões **Gerar** e **Exportar**. | **Sim, o tempo todo** — é o centro de trabalho |
| **Componentes de Projeto** (`ProjectComponent`) | Cada componente **gerado** para um projeto específico (com o código e o resultado da validação). São criados automaticamente quando você clica **Gerar**. | Só para inspecionar (ver código/violações) ou ajustar à mão |
| **Páginas Geradas** (`ProjectPage`) | Cada página **gerada** para um projeto específico, a partir de um `PageTemplate` (com o código e a rota, ex.: `/admin/login`). Criadas automaticamente quando você clica **Gerar**. | Só para inspecionar o código gerado |
| **Histórico de exportação** (`ProjectExport`) | Um registro por vez que você **exporta** um projeto (data, caminho, sucesso). | Só leitura |

> [!example] Onde seus templates entram
> Os templates (Fervor/Palun/Dashforge) **não** viram `Project` diretamente. O caminho é: **template → (Analisar Template) → Design System → escolher um Tipo de Projeto → criar Project → Gerar → Exportar**. O template serve para nascer o *Design System*; o *ProjectType* diz *o que* gerar (componentes **e** páginas); o *Project* amarra os dois.
>
> Não confunda o **template HTML** (Fervor/Palun/Jyotish, que você importa para criar um Design System) com o **PageTemplate** (molde de página do PDGS, como "Login" ou "Blog Detail") — são conceitos diferentes que só compartilham o nome "template".

## ❓ Sobre o botão "Pesquisar"

Em várias listas do admin há uma caixa de busca com o botão **Pesquisar**. Ele **só filtra os registros já cadastrados** naquela lista, pelo nome (ex.: buscar um Projeto chamado "Landing"). Se a lista estiver vazia ou você não digitar nada, clicar em Pesquisar não faz nada visível — é o comportamento normal. **Ele não serve para importar templates** — para isso use [[#2b. Importar/analisar um template existente|Analisar Template]].

## 💡 Dicas e truques

- Rode `python manage.py generate_project <slug> --export` no terminal para fazer o mesmo que os botões, sem abrir o navegador.
- O selo verde "✓ Aderente ao DS" e o vermelho "✗ N violação(ões)" aparecem tanto na lista de projetos (inline) quanto na tela de cada componente.

## ❓ FAQs

**Isso gasta dinheiro?**
Não, enquanto o modo mock estiver ligado. Com Gemini configurado, ainda é grátis dentro do limite (~1500 req/dia).

**Posso usar dois Design Systems no mesmo projeto?**
Não — um `Project` referencia exatamente um `DesignSystem`.

**Como troco a senha do admin?**
Ver abaixo.

### Trocar a senha do admin

No topo direito do painel, clique **CHANGE PASSWORD** (ou acesse `/admin/password_change/` diretamente).

## ⚠️ Limitações conhecidas

- Só existe exportação real para Next.js/React; outras stacks caem num exportador genérico (só gera tokens + código bruto).
- O validador não cobre espaçamentos numéricos "soltos" (`p-4`) — ver [[COMPONENTS#DSValidator]].

## 🆘 Como obter suporte

Projeto de uso interno — sem canal de suporte formal. Para depurar, comece por [[TROUBLESHOOTING]].
