"""
Constrói prompts seguros para os agentes, sempre injetando os tokens do
Design System para que a IA não invente cores/espaçamentos.
"""
from __future__ import annotations

import json


class PromptBuilder:
    def __init__(self, design_system=None):
        self.ds = design_system

    def _tokens(self) -> str:
        colors = getattr(self.ds, "color_palette", {}) or {}
        typo = getattr(self.ds, "typography", {}) or {}
        spacing = getattr(self.ds, "spacing", {}) or {}
        return json.dumps(
            {"colors": colors, "typography": typo, "spacing": spacing},
            ensure_ascii=False, indent=2,
        )

    def build_design_analysis_prompt(self, html: str) -> str:
        return f"""Você é um especialista em Design Systems. Analise o HTML e extraia um
Design System em JSON.

## HTML
```html
{(html or '')[:5000]}
```

## TAREFA
Retorne APENAS JSON válido com as chaves:
- "colors": paleta agrupada em escalas (ex.: {{"primary": {{"500": "#3b82f6"}}}})
- "typography": {{"families": {{"sans": "Inter"}}, "sizes": {{"base": "1rem"}}}}
- "spacing": escala consistente (ex.: {{"sm": "0.5rem", "md": "1rem"}})
- "components": lista [{{"name": "Button", "level": "atom"}}]
"""

    def build_component_prompt(self, spec: dict, level: str) -> str:
        return f"""Você é especialista em componentes React/Tailwind. Crie um componente
seguindo ESTRITAMENTE o Design System abaixo.

## DESIGN SYSTEM (NÃO DESVIE)
```json
{self._tokens()}
```

## ESPECIFICAÇÃO
- Nome: {spec.get('name')}
- Nível Atomic: {level}
- Variantes: {spec.get('variants', [])}
- Props: {spec.get('props', {})}

## REGRAS OBRIGATÓRIAS
1. Use APENAS cores da paleta (ex.: bg-primary-500).
2. NÃO use valores arbitrários (ex.: p-[20px]) nem hex hardcoded.
3. Inclua estados: default, hover, active, disabled, focus.
4. Mobile-first (sm:, md:, lg:). Acessibilidade (ARIA).
5. TypeScript + JSDoc.

## RESPOSTA
Retorne APENAS o código do componente em um bloco ```tsx.
"""

    def build_validation_prompt(self, code: str) -> str:
        return f"""Você é um auditor de Design System. Valide o código abaixo.

## DESIGN SYSTEM
```json
{self._tokens()}
```

## CÓDIGO
```
{code}
```

Liste TODAS as violações (cores não autorizadas, valores arbitrários, tamanhos
fora do padrão) em JSON: {{"is_valid": bool, "violations": [...]}}.
"""
