---
tags: [troubleshooting, pdgs]
---

# 🐛 Troubleshooting

Ver também: [[DEVELOPER-GUIDE]] · [[TESTING]]

## ⚠️ Git raiz errada (crítico)

**Sintomas:** `git status` dentro da pasta do projeto lista arquivos de todo o `C:\Users\Marcelo` (ex.: `.android/`, `.antigravity/`, `Ambiente de Impressão/`) e diz "No commits yet" mesmo com código já escrito.

**Causa:** existe um repositório git inicializado na pasta **home do usuário** (`C:\Users\Marcelo`), não na pasta do projeto. Como não há um `.git` próprio em `m3br-Seguro-Design-System`, o Git "sobe" até achar o repositório do usuário.

**Solução:**
```powershell
cd C:\Users\Marcelo\Documents\m3br-Seguro-Design-System
git init
git add manage.py requirements.txt .env.example .gitignore config core design_system agents projects fixtures docs "prompt mestre.md"
git commit -m "Estrutura inicial do PDGS"
```

> [!danger] Não rode `git add -A` nem `git commit` na pasta home
> Isso incluiria arquivos pessoais/sistema (`.ssh`, `.aws`, credenciais, etc.) sem querer. Sempre confira `git rev-parse --show-toplevel` antes de commitar.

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
