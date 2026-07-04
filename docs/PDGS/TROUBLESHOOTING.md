---
tags: [troubleshooting, pdgs]
---

# 🐛 Troubleshooting

Ver também: [[DEVELOPER-GUIDE]] · [[TESTING]]

## ✅ Git raiz errada (RESOLVIDO)

> [!success] Resolvido
> Criado um repositório git próprio dentro da pasta do projeto (`git init -b main`), com commit inicial. `git rev-parse --show-toplevel` agora aponta para a pasta do projeto, não mais para a home.

**Sintoma que existia:** `git status` dentro da pasta do projeto listava arquivos de todo o `C:\Users\Marcelo` (ex.: `.android/`, `Ambiente de Impressão/`) e dizia "No commits yet".

**Causa:** havia um `.git` na pasta **home** (`C:\Users\Marcelo`) e nenhum `.git` na pasta do projeto — o Git "subia" até achar o repositório da home.

**Como foi resolvido:**
```powershell
cd C:\Users\Marcelo\Documents\m3br-Seguro-Design-System
git init -b main
# .gitignore já protege .env, venv/, db.sqlite3, exports/
git add -A
git commit -m "Estrutura inicial do PDGS"
```

> [!danger] O `.git` da home ainda existe — cuidado
> Continua havendo um repositório git em `C:\Users\Marcelo` (não foi mexido, para não afetar outros usos seus). **Nunca rode `git add -A`/`git commit` a partir da pasta home** — isso poderia commitar arquivos pessoais/segredos (`.ssh`, `.aws`, `.env`). Antes de qualquer commit, confirme onde você está com `git rev-parse --show-toplevel`. Se aquele repositório da home não tem propósito, considere removê-lo com `Remove-Item -Recurse -Force C:\Users\Marcelo\.git` (só se tiver certeza de que não usa).

## ❌ Problema: `loaddata` falha com `NOT NULL constraint failed: ...created_at`

**Sintomas:** `python manage.py loaddata fixtures/initial_data.json` lança `IntegrityError` no campo `created_at`.

**Causa:** `loaddata` faz `save(raw=True)`, que **não** executa `auto_now_add` — o Django espera que o valor já venha no JSON da fixture.

**Solução:** incluir `"created_at": "2026-07-04T00:00:00Z"` explicitamente em cada registro do fixture que tenha campo `auto_now_add=True` (feito em `fixtures/initial_data.json`).

## ❌ Problema: `Invalid HTTP_HOST header: 'testserver'`

**Sintomas:** ao dirigir o admin manualmente com `django.test.Client` fora de uma `TestCase`, todas as requisições retornam 400.

**Causa:** o `test.Client` do Django usa o host `testserver` por padrão; dentro de `TestCase` o Django adiciona isso automaticamente a `ALLOWED_HOSTS`, mas em um script solto (`python -c "..."`) isso não acontece.

**Solução:** adicionar manualmente antes de usar o client:
```python
from django.conf import settings
settings.ALLOWED_HOSTS += ["testserver"]
```
Ou, de forma permanente para testes reais, criar uma suíte com `TestCase`/`pytest-django` (que já cuida disso) — ver [[TESTING]].

## ❌ Problema: `manage.py migrate` recusa múltiplos apps na mesma chamada

**Sintomas:** `python manage.py migrate design_system agents projects` → `error: unrecognized arguments: projects`.

**Causa:** `migrate` aceita **no máximo um** `app_label` por chamada (mais um `migration_name` opcional).

**Solução:** rodar `python manage.py migrate` sem argumentos (aplica tudo) ou um app por vez.

## ❌ Problema: `makemigrations` diz "No changes detected" para apps novos

**Sintomas:** apps recém-criados em `INSTALLED_APPS` não geram migration ao rodar `makemigrations` sem argumentos.

**Causa:** comportamento do Django ao detectar múltiplos apps sem pasta `migrations/` ainda — funciona melhor listando os apps explicitamente.

**Solução:** `python manage.py makemigrations design_system agents projects core` (listando os apps por nome).

## ❌ Problema: Modelo de IA "defasado" na especificação original

**Sintomas:** o `prompt mestre.md` original referenciava `claude-3-5-sonnet-20241022`.

**Causa:** especificação escrita antes do lançamento de modelos mais novos.

**Solução:** o projeto usa `claude-sonnet-4-6` como padrão (`config/settings.py`, `.env`, `core/models.py`) — escolha explícita do desenvolvedor. Para trocar, edite `CLAUDE_MODEL` no `.env` **ou** o campo "Claude · Modelo" no painel **Configuração de IA**.

## ❌ Problema: erro ao instalar lxml (Build Tools)

**Sintomas:**
```
running build_ext
building 'lxml.etree' extension
error: Microsoft Visual C++ 14.0 or greater is required. Get it with "Microsoft C++ Build Tools"...
Failed to build lxml
ERROR: Failed building wheel for lxml
```
ao rodar `pip install -r requirements.txt` no Windows.

**Causa:** `lxml` é uma biblioteca com extensão em C. O PyPI só publica *wheels* (binários pré-compilados) para combinações específicas de Python + SO + arquitetura. Se sua versão do Python (ex.: 3.13, muito recente) ainda não tem wheel publicada para a versão do `lxml` pedida, o `pip` tenta **compilar do zero** — e isso exige o Microsoft Visual C++ Build Tools, que normalmente **não vem instalado** no Windows.

**Diagnóstico usado:** verificamos com `grep lxml` em todo o projeto e confirmamos que **nenhum código real usa `lxml`** — o `BeautifulSoup` em `analyzer.py`/`converter.py` roda com `"html.parser"` (parser nativo do Python, sem compilação). O `lxml` só estava listado no `requirements.txt` "por precaução", sem necessidade.

**Solução aplicada:** removido `lxml` de `requirements.txt`. Rode novamente:
```powershell
pip install -r requirements.txt
```

**Se um dia você precisar mesmo de uma dependência com extensão C sem wheel disponível**, as opções são, em ordem de preferência:
1. Verificar se existe uma versão mais nova do pacote com wheel para sua versão do Python (`pip install <pacote> --only-binary :all:` para forçar e ver o erro exato).
2. Instalar o [Build Tools para Visual Studio](https://visualstudio.microsoft.com/visual-cpp-build-tools/) (carga de trabalho "Desenvolvimento para desktop com C++", ~6 GB).
3. Usar uma versão do Python um pouco mais antiga (ex.: 3.12), que costuma ter cobertura de wheels mais madura.

## ✅ Problema (RESOLVIDO): paleta/fontes somem ao clicar "Criar Design System"

**Sintomas:** na tela **Analisar Template**, a análise mostrava a paleta de cores e as fontes corretamente. Mas ao clicar **"Criar Design System"**, o registro criado vinha com `color_palette={}`, `typography` vazio e `spacing={}` — o Preview de Cores não aparecia na lista.

**Causa:** a tela reaproveitava um único `<form>` para os dois passos (Analisar → Criar). Depois de analisar, o campo de HTML colado era preenchido com o conteúdo inteiro do arquivo (para "lembrar" o que foi analisado). Ao clicar em "Criar Design System", o formulário era reenviado com **esse HTML já preenchido** — e a view só relia o arquivo do disco (e calculava o `base_path` necessário para achar os CSS) quando o campo de HTML estava **vazio**. Na segunda submissão ele não estava mais vazio, então o `base_path` ficava `None`, os CSS não eram lidos de novo, e a paleta/fontes extraídas do CSS se perdiam.

**Solução:** a view agora **sempre relê o arquivo do disco** quando um caminho é informado (em vez de só quando o campo de HTML está vazio), e não ecoa mais o HTML inteiro de volta no textarea (evita o problema e também deixa a tela mais leve — o arquivo do Jyotish, por exemplo, tem ~78 KB). Corrigido em `design_system/admin.py::analyze_view`.

**Se você criou um Design System com paleta vazia antes desta correção:** apague-o e refaça a análise — ou edite o `color_palette`/`typography` manualmente no admin.

## 🔍 Como debugar em geral

1. `python manage.py check` primeiro — pega a maioria dos erros de configuração.
2. Para lógica de services, rode um trecho isolado via `python manage.py shell` (mais rápido que subir o servidor inteiro).
3. Para o fluxo Gerar/Exportar, confira a tabela `AgentTask` — todo erro de IA fica registrado em `error_message` com `status="failed"`.

## 📞 Quando e como pedir ajuda

Projeto de uso pessoal — sem canal formal. Ao reportar um problema (para si mesmo no futuro, ou em uma issue), inclua: comando exato rodado, traceback completo, e se `USE_MOCK_AI` estava ligado ou desligado.

## 🔗 Links úteis

- [Documentação oficial do Django](https://docs.djangoproject.com/)
- [Documentação do Gemini API](https://ai.google.dev/)
- [Documentação do Claude API](https://docs.claude.com/)
