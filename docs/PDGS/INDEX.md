---
tags: [hub, pdgs]
---

# 📚 PDGS — Central de Documentação

> [!info] Sobre este hub
> Este é o painel de navegação da documentação do **PDGS — Plataforma de Design System Gerador Seguro**. Todos os documentos abaixo estão neste mesmo cofre Obsidian.

**Status do projeto:** 🟢 MVP funcional (4 etapas do plano original entregues e verificadas)
**Última atualização:** 2026-07-04
**Local do código:** `C:\Users\Marcelo\Documents\m3br-Seguro-Design-System`

> [!success] Versionamento ativo
> O projeto tem um repositório git próprio (branch `main`), criado nesta pasta com commit inicial. Detalhes e uma ressalva sobre o `.git` da home em [[TROUBLESHOOTING#✅ Git raiz errada (RESOLVIDO)]].

---

## 🗺️ Mapa da documentação

### Para conhecer o projeto
- [[README]] — visão geral rápida e quick start
- [[PROJECT-OVERVIEW]] — o que é, por quê, para quem, status

### Para entender como funciona
- [[ARCHITECTURE]] — apps, fluxo de dados, diagramas
- [[COMPONENTS]] — cada módulo/serviço explicado
- [[DESIGN-SYSTEM]] — o conceito de Design System no PDGS (dado + admin)
- [[API]] — "API" interna (funções Python, não é REST)

### Para configurar e rodar
- [[CONFIGURATION]] — .env, painel de IA no admin, settings.py
- [[DEPENDENCIES]] — tudo que está no requirements.txt e por quê

### Para usar
- [[USER-GUIDE]] — guia de quem opera o admin do PDGS
- [[TEST-WALKTHROUGH]] — ✅ roteiro de teste guiado, passo a passo (comece por aqui para validar o sistema)

### Para desenvolver
- [[DEVELOPER-GUIDE]] — setup, convenções, git workflow
- [[TESTING]] — estado atual dos testes (ainda manual)
- [[TROUBLESHOOTING]] — problemas reais já enfrentados e soluções

### Para o futuro
- [[DEPLOYMENT]] — checklist para quando for ao ar (ainda não implantado)
- [[ROADMAP]] — próximos passos
- [[CHANGELOG]] — histórico de mudanças

### Diagramas
- [[diagrams/arquitetura-geral|Arquitetura Geral]]
- [[diagrams/fluxo-geracao|Fluxo de Geração de Projeto]]
- [[diagrams/entidade-relacionamento|Entidade-Relacionamento]]

---

## ⚡ Atalhos úteis

```powershell
# Ativar o ambiente virtual
.\venv\Scripts\Activate.ps1

# Rodar o servidor
python manage.py runserver

# Gerar e exportar um projeto de exemplo
python manage.py generate_project demo-landing --export
```

- Admin: `http://127.0.0.1:8000/admin`
- Painel de IA: Admin → **Configuração de IA**
- Trocar senha do admin: Admin → link **CHANGE PASSWORD** (topo direito)

## 📊 Status por etapa

| Etapa | Escopo | Status |
|---|---|---|
| 1 | Fundação Django + models (4 apps) | ✅ Concluída |
| 2 | Services offline (analyzer/converter/validator) | ✅ Concluída |
| 3 | Telas no admin (Gerar/Exportar/badges) | ✅ Concluída |
| 4 | Agentes de IA + geração ponta a ponta | ✅ Concluída |
| 5 | Testes automatizados | ⚪ Não iniciada |
| 6 | Deploy em produção | ⚪ Não iniciada |
