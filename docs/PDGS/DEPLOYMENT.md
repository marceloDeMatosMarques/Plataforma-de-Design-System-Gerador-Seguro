---
tags: [deployment, pdgs]
---

# 🚀 Deployment

Ver também: [[CONFIGURATION]] · [[DEPENDENCIES]]

> [!warning] Status atual: NÃO implantado
> Este projeto roda hoje apenas localmente (`manage.py runserver`). Este documento é um **checklist preparatório**, não um relato de um deploy real. Nada aqui foi executado ainda.

## 🌍 Ambientes disponíveis

| Ambiente | Status |
|---|---|
| Desenvolvimento local | ✅ Funcional (SQLite + mock) |
| Staging | ⚪ Não configurado |
| Produção | ⚪ Não configurado |

## 🚀 Processo de deploy (planejado)

1. Provisionar servidor com Python 3.13.
2. Definir `DATABASE_URL` apontando para um PostgreSQL gerenciado.
3. Definir `SECRET_KEY` nova, `DEBUG=False`, `ALLOWED_HOSTS` com o domínio real.
4. Instalar dependências: `pip install -r requirements.txt` + descomentar `gunicorn`/`psycopg2-binary` no `requirements.txt`.
5. `python manage.py migrate`
6. `python manage.py collectstatic --noinput`
7. Subir com `gunicorn config.wsgi:application`.
8. Configurar proxy reverso (nginx/Caddy) na frente do gunicorn.
9. Preencher as chaves de IA pelo painel **Configuração de IA** (evita guardar segredo em variável de ambiente do servidor).

## 🔧 Configurações específicas por ambiente

Ver tabela completa em [[CONFIGURATION#🌍 Configurações por ambiente]].

## 🔄 CI/CD

Não configurado. Não há `.github/workflows`, `.gitlab-ci.yml` ou equivalente. Ver [[ROADMAP]].

## 🔑 Credenciais e acessos necessários

- Acesso ao servidor/host escolhido.
- Credenciais do banco PostgreSQL de produção.
- Chaves de API de IA (Gemini/Claude/OpenAI) — inseridas pelo admin, não pelo servidor.

## 📊 Monitoramento e logs

Não configurado. Recomendado ao implantar: `sentry-sdk` para erros, e logs estruturados do Django (`LOGGING` em `settings.py`, hoje ausente).

## 🔙 Rollback

Não aplicável ainda (sem deploy). Quando existir: manter `migrate` reversível (evitar `RunPython` irreversível sem `reverse_code`) e versionar tags de release no git.

## ⚠️ Checklist pré-deploy

- [ ] `DEBUG=False`
- [ ] `SECRET_KEY` única e fora do controle de versão
- [ ] `ALLOWED_HOSTS` restrito ao domínio real
- [ ] Banco de produção configurado (`DATABASE_URL`)
- [ ] `collectstatic` rodado
- [ ] Repositório git corrigido (ver [[TROUBLESHOOTING]])
- [ ] Testes automatizados existindo e passando (ver [[TESTING]] — hoje inexistentes)

## ✅ Checklist pós-deploy

- [ ] Login no admin funciona
- [ ] `Configuração de IA` acessível e chaves configuráveis
- [ ] Fluxo Gerar → Exportar funciona em produção com um projeto de teste
- [ ] Arquivos estáticos do admin carregando (CSS/JS)
