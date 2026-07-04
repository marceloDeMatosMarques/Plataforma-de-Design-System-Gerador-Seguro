---
tags: [testing, walkthrough, pdgs]
---

# ✅ Roteiro de Teste Guiado (passo a passo)

Ver também: [[TESTING]] · [[USER-GUIDE]] · [[TROUBLESHOOTING]]

> [!tip] Como usar
> Siga na ordem — cada nível depende do anterior. Marque `[x]` conforme funciona. Se algo falhar, **pare nesse ponto** (não adianta testar o nível seguinte) e veja [[TROUBLESHOOTING]].

> [!info] Ordem certa: por que começar pela fundação
> Não adianta testar "Gerar projeto" se o servidor nem sobe. A regra é: **fundação → configuração → dados → geração → validação**. Cada nível só faz sentido se o anterior passou.

---

## 🟢 Nível 0 — Fundação (teste PRIMEIRO)

Se isto não passar, nada mais funciona.

- [x] **0.1 — O servidor sobe.**
  ```powershell
  .\venv\Scripts\Activate.ps1
  python manage.py runserver
  ```
  ✅ Esperado: `Starting development server at http://127.0.0.1:8000/` sem tracebacks.

- [x] **0.2 — Login no admin.** Abra `http://127.0.0.1:8000/admin` e entre com sua conta `marcelo`.
  ✅ Esperado: página inicial do admin com as seções **Core, Design system, Agents, Projects**.

---

## 🔵 Nível 1 — Configuração de IA

- [x] **1.1 — Ver o painel de situação.** Admin → **Core → Configuração de IA**.
  ✅ Esperado: no topo, o painel **"Situação atual"** mostrando um aviso amarelo ("MODO TESTE LIGADO") e a tabela de provedores com prévia mascarada das chaves.

- [x] **1.2 — Confirmar o modo de teste.** Deixe **"Modo de teste (mock)" LIGADO** por enquanto (todos os próximos testes rodam de graça, sem IA real).

> [!note] Só desligue o mock depois
> Deixe a IA real para o Nível 5. Todo o fluxo (importar → gerar → exportar) funciona no mock.

---

## 🟣 Nível 2 — Design System (entrada de dados)

Duas formas: importar de um template, ou cadastrar à mão. Teste a importação (é a novidade):

> [!danger] NÃO use a caixa "Pesquisar" para importar
> A caixa **Pesquisar** (com a lupa) só **filtra** a lista pelo nome — colar um caminho ali não importa nada (e não apaga nada). O que importa é o **botão "ANALISAR TEMPLATE"**, no **topo direito**, ao lado de "Adicionar". São coisas diferentes na mesma tela:
> ```
> [ ANALISAR TEMPLATE ]  [ ADICIONAR + ]   ← botões (topo direito) — use este
> 🔍 [____________] [Pesquisar]            ← caixa de busca (só filtra)
> ```

> [!tip] Atalho: já existe um "Demo DS" pronto
> Se quiser pular a importação por agora, já há um **Demo DS** (com cores hex preenchidas) no banco — vá direto para o Nível 3 usando ele. Volte ao 2.1 quando quiser testar a importação de verdade.

- [ ] **2.1 — Analisar um template.** Admin → **Design Systems** → botão **"Analisar Template"** (topo direito, **não** a caixa Pesquisar).
  No campo de caminho, cole (ajuste ao seu caminho real):
  ```
  C:\Users\Marcelo\Documents\Astro-sistemas\themas\palun-personal-portfolio-html-template-2023-11-27-05-16-17-utc\palun\index.html
  ```
  Clique **Analisar**.
  ✅ Esperado: seção "Resultado da análise" com fontes, espaçamentos e componentes encontrados.

- [ ] **2.2 — Criar o Design System.** Dê um nome (ex.: "Palun DS") e clique **Criar Design System**.
  ✅ Esperado: redireciona para a edição do DS recém-criado, com mensagem de sucesso.

- [ ] **2.3 — Preencher a paleta de cores.** No DS criado, edite o campo `color_palette` (JSON). Ex.:
  ```json
  {"primary": {"500": "#6c5ce7"}, "secondary": {"500": "#00b894"}, "neutral": {"600": "#636e72"}}
  ```
  Salve.
  ✅ Esperado: na lista de Design Systems, o "Preview de cores" mostra os quadradinhos coloridos.

> [!warning] Por que preencher cores à mão?
> Palun/Fervor são Bootstrap — a análise identifica componentes e fontes, mas não extrai valores hex. Ver [[USER-GUIDE#2b. Importar/analisar um template existente]].

---

## 🟠 Nível 3 — Geração (o núcleo do sistema)

- [ ] **3.1 — Criar um Projeto.** Admin → **Projects → Projetos → Adicionar**.
  - Nome: "Teste Palun"
  - Tipo de projeto: **Landing Page**
  - Design System: o "Palun DS" do nível anterior
  - Stack: **Next.js + React**
  Salve.

- [ ] **3.2 — Gerar.** Na tela do projeto (ou na lista), clique **Gerar**.
  ✅ Esperado: mensagem "5 componente(s) gerado(s). Todos aderentes ao DS: sim". Status muda para **Pronto**.

- [ ] **3.3 — Ver os componentes.** Admin → **Componentes de Projeto** (ou o inline dentro do projeto).
  ✅ Esperado: 5 componentes, cada um com selo verde **"✓ Aderente ao DS"**.

- [ ] **3.4 — Exportar.** No projeto, clique **Exportar**.
  ✅ Esperado: mensagem com o caminho `exports\teste-palun`. Status muda para **Exportado**.

- [ ] **3.5 — Conferir o export.** No Explorer, abra `exports\teste-palun\`.
  ✅ Esperado: `package.json`, `tailwind.config.js`, `README.md`, e `src/components/atoms|molecules|organisms/*.tsx`.

---

## 🔴 Nível 4 — Validação de segurança (o diferencial "Seguro")

Testa se o `DSValidator` realmente barra código fora do padrão.

- [ ] **4.1 — Testar detecção via terminal** (não há botão "revalidar" ainda):
  ```powershell
  python -c "import django,os; os.environ['DJANGO_SETTINGS_MODULE']='config.settings'; django.setup(); from agents.services.validator import DSValidator; from design_system.models import DesignSystem; ds=DesignSystem.objects.get(name='Palun DS'); r=DSValidator(ds).validate('className=\"bg-primary-500 text-blue-500 p-[20px]\"'); print(r['summary']); [print(' -', v['type'], v['found']) for v in r['violations']]"
  ```
  ✅ Esperado: detecta `text-blue-500` (cor fora da paleta) e `p-[20px]` (valor arbitrário).

> [!tip] Quer testar isso pela tela?
> Hoje a revalidação é só por terminal. Dá para adicionar um botão **"Revalidar"** na tela do componente — peça se quiser.

---

## 🟡 Nível 5 — IA real (opcional, gasta cota)

Só depois que tudo acima passou:

- [ ] **5.1 — Configurar uma chave real.** Configuração de IA → cole a chave real do **Gemini** (grátis) → **desligue o Modo de teste** → salve.
- [ ] **5.2 — Gerar de novo.** Crie um novo projeto e clique **Gerar**.
  ✅ Esperado: componentes com código real (diferente entre si), não o mock repetido. Cada geração vira um `AgentTask` com `provider_used=gemini`.

---

## Resumo da ordem

```
Nível 0  Servidor sobe + login          ← comece AQUI
Nível 1  Configuração de IA (ver painel)
Nível 2  Importar template → Design System → cores
Nível 3  Projeto → Gerar → Exportar
Nível 4  Validador barra código errado
Nível 5  IA real (opcional)
```
