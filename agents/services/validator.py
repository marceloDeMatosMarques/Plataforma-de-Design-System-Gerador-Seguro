"""
Validador de aderência ao Design System (offline, sem IA).

Detecta violações reais em código de componentes:
  1. Valores arbitrários do Tailwind:  bg-[#123456], p-[20px], text-[13px]
  2. Cores hardcoded (hex):            #fff, #3b82f6
  3. Cores fora da paleta do DS:       bg-blue-500 quando o DS só tem primary/secondary

Aceita tanto uma instância de design_system.models.DesignSystem quanto um dict
no formato {"color_palette": {...}, "spacing": {...}}.
"""
from __future__ import annotations

import re
from dataclasses import asdict, dataclass


# Famílias de cor conhecidas do Tailwind (para distinguir cor de outra utilidade).
_TAILWIND_COLOR_FAMILIES = {
    "slate", "gray", "zinc", "neutral", "stone", "red", "orange", "amber",
    "yellow", "lime", "green", "emerald", "teal", "cyan", "sky", "blue",
    "indigo", "violet", "purple", "fuchsia", "pink", "rose",
    "primary", "secondary", "success", "danger", "warning", "info", "light", "dark",
}
# Cores que sempre são permitidas (neutras/estruturais).
_ALWAYS_ALLOWED = {"white", "black", "transparent", "current", "inherit"}

_ARBITRARY_RE = re.compile(r"\b([a-z]+(?:-[a-z]+)*)-\[[^\]]+\]")
_HEX_RE = re.compile(r"#[0-9a-fA-F]{3}(?:[0-9a-fA-F]{3})?(?:[0-9a-fA-F]{2})?\b")
_COLOR_UTIL_RE = re.compile(r"\b(bg|text|border|ring|from|to|via)-([a-z]+)-(\d{2,3})\b")


@dataclass
class Violation:
    type: str          # "arbitrary" | "color" | "hex" | "spacing"
    found: str
    message: str
    suggestion: str = ""


class DSValidator:
    """Valida se um código de componente segue estritamente o Design System."""

    def __init__(self, design_system):
        palette, spacing = self._extract(design_system)
        self.allowed_colors = {str(k).lower() for k in palette.keys()} | _ALWAYS_ALLOWED
        self.allowed_spacing = {str(k).lower() for k in spacing.keys()}

    @staticmethod
    def _extract(ds) -> tuple[dict, dict]:
        if isinstance(ds, dict):
            return ds.get("color_palette", {}) or {}, ds.get("spacing", {}) or {}
        # instância de DesignSystem
        return (getattr(ds, "color_palette", {}) or {}, getattr(ds, "spacing", {}) or {})

    # ------------------------------------------------------------------ #
    def validate(self, code: str) -> dict:
        code = code or ""
        violations: list[Violation] = []

        # 1) Valores arbitrários  ex.: p-[20px], bg-[#fff]
        for m in _ARBITRARY_RE.finditer(code):
            violations.append(
                Violation(
                    type="arbitrary",
                    found=m.group(0),
                    message="Valor arbitrário não permitido; use um token do Design System.",
                )
            )

        # 2) Cores hex hardcoded
        for m in _HEX_RE.finditer(code):
            violations.append(
                Violation(
                    type="hex",
                    found=m.group(0),
                    message="Cor hardcoded (hex); use uma cor da paleta (ex.: bg-primary-500).",
                )
            )

        # 3) Utilitários de cor fora da paleta do DS
        seen: set[str] = set()
        for m in _COLOR_UTIL_RE.finditer(code):
            token, family = m.group(0), m.group(2).lower()
            if family not in _TAILWIND_COLOR_FAMILIES:
                continue  # não é utilitário de cor (ex.: gap-4 não bate aqui)
            if family in self.allowed_colors or token in seen:
                continue
            seen.add(token)
            allowed = ", ".join(sorted(self.allowed_colors - _ALWAYS_ALLOWED)) or "(paleta vazia)"
            violations.append(
                Violation(
                    type="color",
                    found=token,
                    message=f"Cor '{family}' fora do Design System. Permitidas: {allowed}.",
                    suggestion=token.replace(family, next(iter(sorted(self.allowed_colors - _ALWAYS_ALLOWED)), family)),
                )
            )

        return {
            "is_valid": len(violations) == 0,
            "violations": [asdict(v) for v in violations],
            "summary": (
                "Componente aderente ao Design System."
                if not violations
                else f"{len(violations)} violação(ões) encontrada(s)."
            ),
        }
