---
tags: [roadmap, pdgs]
---

# 🗺️ Roadmap

Ver também: [[CHANGELOG]] · [[PROJECT-OVERVIEW#O-que-NÃO-existe-ainda]]

> [!info] Sem prazos fixos
> Este é um backlog priorizado por impacto, não um cronograma — projeto de ritmo pessoal.

## 🔴 Prioridade alta (destrava risco real)

- [x] ~~**Gerar templates de página, não só componentes**~~ — ✅ FEITO. Novo sistema `PageTemplate`/`ProjectPage`/`PageGenerator`: templates obrigatórios (login/logout/profile/settings/dashboard) entram em todo projeto; templates públicos (Home/About/Pricing/Contact, Blog/Product/Service/Case List+Detail) são associados por `ProjectType.default_page_templates`. Botão "Gerar" agora cria componentes **e** páginas; "Exportar" grava `src/app/<rota>/page.tsx`. Testado numa Landing Page: 9 páginas geradas e exportadas corretamente (incluindo rota dinâmica `/blog/[slug]`). Ver [[COMPONENTS#📄 Páginas geradas (o que o PDGS monta)]].
  - Pendência menor: os 8 templates de lista/detalhe (Blog, Product, Service, Case) existem na fixture mas não estão associados a nenhum `ProjectType` ainda — só a Landing Page tem templates públicos associados. Associar quando criar tipos de projeto de blog/e-commerce/portfólio.

- [x] ~~**Corrigir a raiz do repositório git**~~ — ✅ FEITO. `git init -b main` + commit inicial na pasta do projeto. Ver [[TROUBLESHOOTING#✅ Git raiz errada (RESOLVIDO)]]. (Nota: o `.git` da home ainda existe — não mexer sem certeza.)
- [ ] **Apertar o `DSValidator` para espaçamentos nomeados** — hoje `p-4` (Tailwind padrão) passa mesmo quando o Design System só define tokens nomeados (`p-md`). Ver [[COMPONENTS#DSValidator]].

## 🟡 Prioridade média

- [ ] **Analisar múltiplas páginas de uma vez (agregação)** — hoje "Analisar Template" só olha 1 arquivo por vez. Sites baixados por ferramentas tipo `vibe-Downloader-designer` (crawl completo, uma pasta por rota) se beneficiariam de agregar sinal de várias páginas (mais variações de botão/card/input aparecem). Ideia inspirada num projeto separado do usuário; não implementada ainda.
- [ ] **Importar componentes já separados** (ex.: pastas `components/atoms|molecules|organisms/*.html` que ferramentas de extração externas já geram) — hoje o PDGS não sabe ler isso, só analisa o HTML da página inteira com heurística própria.

- [ ] **Testes automatizados** (`pytest-django`) — usar os casos já documentados em [[TESTING]] como roteiro inicial.
- [x] ~~**Tela de "Analisar Template"** no admin~~ — ✅ FEITO. Admin → Design Systems → botão "Analisar Template". Aponta um arquivo (com **navegador de arquivos** embutido) ou cola HTML; extrai fontes/espaçamentos/componentes e cria o `DesignSystem`. Ver [[USER-GUIDE#2b. Importar/analisar um template existente]].
- [x] ~~**Extrair cores hex de templates Bootstrap**~~ — ✅ FEITO. Ao informar o caminho do arquivo, o analisador lê os **CSS ligados** (ignora CSS de biblioteca), extrai fontes reais (filtra fontes de ícone) e monta uma paleta primary/secondary/neutral por frequência de uso. Testado no Jyotish (roxo #75429c, laranja #ee8722, Roboto).
- [x] ~~**Extrair espaçamentos de templates com classes semânticas (sem utilitárias)**~~ — ✅ FEITO. Templates como Jyotish usam classes próprias (`hs_header_wrapper`) em vez de `p-3`/`mt-4`, então a análise por classe HTML não achava nada. Agora, se não houver classes utilitárias, o analisador extrai os valores de `padding`/`margin` mais frequentes do CSS e monta uma escala nomeada (`xs`..`4xl`). Testado no Jyotish: 8 valores de 5px a 100px viraram uma escala de `0.312rem` a `6.25rem`.
- [ ] **Exportador para Python/Flask** — hoje só `export_nextjs()` é completo; o fallback genérico (`export_generic()`) só grava tokens + código bruto, sem estrutura de app Flask de verdade.
- [ ] **Auditoria de acessibilidade** no `DSValidator` — o prompt já pede ARIA/estados, mas nada verifica isso no código gerado (só tokens de design são auditados hoje).

## 🟢 Prioridade baixa / nice-to-have

- [ ] CI/CD básico (lint + testes) assim que a suíte de testes existir.
- [ ] Criptografar as chaves de API no banco (`AISettings`) em vez de texto plano mascarado só na UI.
- [ ] Interface própria fora do Django Admin, se o uso deixar de ser só interno.
- [ ] Suporte a temas dark/light dentro de um `DesignSystem`.
- [ ] Rate limiting/retry mais sofisticado no `AIProvider` (hoje é fallback simples entre provedores, sem backoff).

## Ideias descartadas (por ora)

- **Celery/execução assíncrona** para geração de projetos — descartado na Etapa 4 em favor de execução síncrona + mock, por simplicidade. Reconsiderar só se o volume de componentes por projeto crescer muito (hoje 5 componentes rodam em segundos no mock).
- **DRF/API REST** — sem necessidade enquanto o único cliente for o Django Admin.
