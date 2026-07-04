---
tags: [overview, pdgs]
---

# 🎯 Visão Geral do Projeto

Ver também: [[README]] · [[ARCHITECTURE]] · [[ROADMAP]]

## O que é este projeto?

O **PDGS (Plataforma de Design System Gerador Seguro)** é uma aplicação Django que padroniza a criação de Design Systems para projetos front-end, usando agentes de IA para gerar componentes e um **validador determinístico** para garantir que a IA nunca fuja dos tokens de design definidos (cores, espaçamentos, tipografia).

> [!example] Analogia
> É como ter um "guardião" entre a IA e o código final: a IA propõe um componente, o validador confere linha por linha se ele só usa cores/espaçamentos aprovados — se não usar, a violação aparece destacada no admin antes de qualquer coisa ir para produção.

## Qual problema resolve?

Ao pedir para uma IA gerar componentes repetidamente, é comum ela **inventar** cores (`bg-blue-500`) ou espaçamentos (`p-[13px]`) fora do padrão do projeto, gerando inconsistência visual que se acumula com o tempo. O PDGS resolve isso:

1. Fixando os tokens do Design System em um só lugar (`DesignSystem.color_palette/typography/spacing`).
2. Injetando esses tokens em **todo** prompt enviado à IA ([[COMPONENTS#PromptBuilder]]).
3. Auditando o código gerado com regex determinística — não depende da IA "se comportar" ([[COMPONENTS#DSValidator]]).

## Quem é o público-alvo?

Uso atual: **interno/pessoal** (desenvolvedor freelancer/agência que constrói múltiplos projetos front-end e quer reaproveitar um pipeline de geração assistida por IA). Não há usuários externos nem multi-tenant implementado.

## ✨ Principais funcionalidades

- Cadastro de **Design Systems** reutilizáveis (paleta, tipografia, espaçamento).
- **Análise offline** de templates HTML existentes para extrair um Design System (`TemplateAnalyzer`).
- **Conversão** Bootstrap → Tailwind por tabela de mapeamento (`BootstrapToTailwindConverter`).
- **Geração de componentes** via IA multi-provedor com fallback automático (Gemini → Claude/OpenAI).
- **Validação determinística** (offline) de aderência ao Design System.
- **Exportação** para um projeto Next.js pronto (`package.json`, `tailwind.config`, componentes por nível Atomic Design).
- Painel de configuração de IA **direto no admin**, sem precisar editar `.env` em produção.
- **Modo mock**: desenvolve e testa o fluxo inteiro sem gastar nenhuma chamada de API.

## 🏆 Diferenciais

- **"Seguro" é literal, não marketing**: existe um validador de código rodando de verdade, com testes manuais confirmando que ele pega violações (`[[TESTING]]`).
- **Sem vendor lock-in de IA**: troca de provedor é uma configuração, não uma reescrita de código (`AIProvider`).
- **Zero custo para desenvolver**: todo o pipeline (gerar → validar → exportar) foi construído e testado com `USE_MOCK_AI=True`.

## 📊 Status atual do desenvolvimento

| Etapa do plano original | Status |
|---|---|
| 1. Fundação Django + models | ✅ Concluída |
| 2. Services offline (analyzer/converter/validator) | ✅ Concluída |
| 3. Telas no admin (Gerar/Exportar/badges) | ✅ Concluída |
| 4. Agentes de IA + pipeline completo | ✅ Concluída |

**O que NÃO existe ainda** (ver [[ROADMAP]]):
- Testes automatizados (pytest) — hoje a validação é manual, documentada em [[TESTING]].
- CI/CD.
- Deploy em produção — ver [[DEPLOYMENT]].
- Repositório git próprio isolado — ver [[TROUBLESHOOTING#⚠️ Git raiz errada (crítico)]].
- Interface fora do Django Admin.
- Exportação para stacks Python/Flask (só Next.js/React implementado; há um fallback genérico).

## 🔗 Links importantes

- Código: `C:\Users\Marcelo\Documents\m3br-Seguro-Design-System` (local, sem remoto configurado)
- Especificação original: `prompt mestre.md` (raiz do projeto)
- Painel de IA: `/admin/core/aisettings/`
