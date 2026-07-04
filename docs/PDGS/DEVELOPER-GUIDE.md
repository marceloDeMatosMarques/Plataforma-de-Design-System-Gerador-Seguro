---
tags: [developer-guide, pdgs]
---

# 💻 Guia do Desenvolvedor

Ver também: [[ARCHITECTURE]] · [[TESTING]] · [[TROUBLESHOOTING]]

## Setup inicial

### 🖥️ Requisitos de sistema (Windows)

| Requisito | Detalhe |
|---|---|
| **Windows** | 10 ou 11 (64-bit) |
| **Python** | 3.13 — instalar do [python.org](https://www.python.org/downloads/), marcando **"Add python.exe to PATH"** no instalador |
| **pip** | vem junto com o Python (25.x neste projeto) |
| **PowerShell** | shell principal do projeto (não usamos WSL/bash como padrão) |
| **Política de execução do PowerShell** | precisa permitir rodar o script de ativação do venv — ver abaixo |
| **Espaço em disco** | ~200 MB para `venv/` + dependências |

> [!warning] Ativar o venv pode falhar com "Execution Policy"
> Se `.\venv\Scripts\Activate.ps1` der erro de política de segurança, rode uma vez (no PowerShell, não precisa ser admin):
> ```powershell
> Set-ExecutionPolicy -Scope Process -ExecutionPolicy RemoteSigned
> ```
> Isso libera scripts **só para a sessão atual** do PowerShell — é seguro e não precisa repetir depois de reiniciar o terminal (repete a cada nova janela).

> [!danger] NÃO é necessário instalar o Microsoft C++ Build Tools
> Se aparecer o erro abaixo ao instalar dependências, **não é preciso** baixar o Build Tools (~6 GB) — é sinal de que uma dependência desnecessária (`lxml`) tentou compilar do zero por falta de wheel pronta para sua versão do Python:
> ```
> error: Microsoft Visual C++ 14.0 or greater is required...
> Failed to build lxml
> ```
> **Solução aplicada no projeto:** removemos `lxml` do `requirements.txt` — o parsing de HTML usa `"html.parser"` (nativo do Python, já vem instalado, zero compilação). Se você já tinha essa versão antiga do `requirements.txt`, rode `pip install -r requirements.txt` novamente após atualizar o arquivo. Detalhe completo em [[TROUBLESHOOTING#❌ Problema: erro ao instalar lxml (Build Tools)]].
>
> Isso só seria necessário se, no futuro, alguma dependência **realmente** exigir compilação C/C++ sem wheel disponível para Windows + Python 3.13 — nesse caso (raro), instale o [Build Tools para Visual Studio](https://visualstudio.microsoft.com/visual-cpp-build-tools/) com a carga de trabalho "Desenvolvimento para desktop com C++".

Não há Node.js/npm envolvido **neste** repositório — o Next.js só existe nos projetos **exportados** para `exports/`.

### Clonagem e instalação

```powershell
# (repositório ainda não versionado formalmente — ver TROUBLESHOOTING)
cd m3br-Seguro-Design-System

# Criar e ativar o ambiente virtual
python -m venv venv
.\venv\Scripts\Activate.ps1

# Instalar dependências
pip install -r requirements.txt
```

### Configuração do ambiente

```powershell
copy .env.example .env
# edite .env conforme CONFIGURATION.md
```

### Rodar localmente

```powershell
python manage.py migrate
python manage.py loaddata fixtures\initial_data.json
python manage.py createsuperuser
python manage.py runserver
```

### Hot reload e debugging

O `runserver` do Django já recarrega automaticamente ao salvar arquivos `.py`. Para debug interativo:

```powershell
python manage.py shell
```

ou rode um trecho pontual:

```powershell
python -c "import django; django.setup(); from projects.models import Project; print(Project.objects.all())"
```

(defina `DJANGO_SETTINGS_MODULE=config.settings` antes, se rodar fora do `manage.py shell`.)

## Desenvolvimento

### Onde criar novos arquivos

| Tipo de código | Local |
|---|---|
| Novo model | `<app>/models.py` |
| Nova regra de negócio | `<app>/services/<nome>.py` (nunca dentro do model ou do admin) |
| Nova tela/ação no admin | `<app>/admin.py` (usar `get_urls()` para views customizadas, como em `ProjectAdmin`) |
| Novo comando de terminal | `<app>/management/commands/<nome>.py` |

### Convenções de código

- **Português** nos textos voltados ao usuário (help_text, mensagens, `verbose_name`); **inglês** em nomes de classes/métodos/variáveis.
- Services são classes com métodos públicos claros (`analyze()`, `convert()`, `validate()`, `export()`) — sem estado escondido além do que o `__init__` recebe.
- Nenhuma chamada de IA direta em `models.py`/`admin.py` — sempre via `agents.services.ai_provider.AIProvider`.

### Como adicionar um novo agente/especialidade

1. Adicione a opção em `Agent.SPECIALTIES` (`agents/models.py`).
2. Crie o prompt correspondente em `PromptBuilder`.
3. Adicione o método de alto nível em `AgentManager`.
4. (Opcional) Cadastre um registro padrão em `fixtures/initial_data.json`.

### Como adicionar um novo tipo de exportação (ex.: Flask)

Implemente um novo método em `ProjectExporter` (seguindo o padrão de `export_nextjs()`) e adicione a stack em `Project.TECH_STACKS` + no `if` de `ProjectExporter.export()`.

### Como escrever testes

Ainda não há suíte automatizada — ver [[TESTING]] para o estado atual e a recomendação (`pytest-django`).

## 🌿 Git Workflow

> [!warning] Problema atual — leia antes de commitar
> O `git status` deste projeto aponta para a raiz em `C:\Users\Marcelo` (pasta de usuário inteira), não para a pasta do projeto. **Não rode `git add`/`git commit` até corrigir isso** — ver [[TROUBLESHOOTING#⚠️ Git raiz errada (crítico)]].

Workflow recomendado assim que o repositório for corrigido:

- Branches: `main` (estável) + branches de feature (`feature/<nome>`).
- Commits: mensagens no imperativo, curtas, descrevendo o "porquê" (ex.: `fix: valida espaçamento nomeado no DSValidator`).
- Pull requests: revisão antes de mergear em `main` (mesmo sendo projeto solo, ajuda a revisar com calma).

## 🛠️ Ferramentas recomendadas

- **VS Code** com extensão oficial *Python* + *Django* (syntax highlight de templates/admin).
- **DB Browser for SQLite** para inspecionar `db.sqlite3` durante o desenvolvimento.
- `python manage.py shell_plus` (via `django-extensions`, não instalado ainda) se quiser autoimport de models.
