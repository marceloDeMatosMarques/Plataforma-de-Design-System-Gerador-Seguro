---
tags: [roadmap, pdgs]
---

# 🗺️ Roadmap

Ver também: [[CHANGELOG]] · [[PROJECT-OVERVIEW#O-que-NÃO-existe-ainda]]

> [!info] Sem prazos fixos
> Este é um backlog priorizado por impacto, não um cronograma — projeto de ritmo pessoal.

## 🔴 Prioridade alta (destrava risco real)

- [x] ~~**Corrigir a raiz do repositório git**~~ — ✅ FEITO. `git init -b main` + commit inicial na pasta do projeto. Ver [[TROUBLESHOOTING#✅ Git raiz errada (RESOLVIDO)]]. (Nota: o `.git` da home ainda existe — não mexer sem certeza.)
- [ ] **Apertar o `DSValidator` para espaçamentos nomeados** — hoje `p-4` (Tailwind padrão) passa mesmo quando o Design System só define tokens nomeados (`p-md`). Ver [[COMPONENTS#DSValidator]].

## 🟡 Prioridade média

- [ ] **Testes automatizados** (`pytest-django`) — usar os casos já documentados em [[TESTING]] como roteiro inicial.
- [x] ~~**Tela de "Analisar Template"** no admin~~ — ✅ FEITO. Admin → Design Systems → botão "Analisar Template". Cola HTML ou aponta um arquivo, extrai fontes/espaçamentos/componentes e cria o `DesignSystem`. Ver [[USER-GUIDE#2b. Importar/analisar um template existente]].
  - Melhoria pendente: **extrair cores hex** de templates Bootstrap (hoje só extrai nomes de classe; cores ficam para preencher à mão).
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
