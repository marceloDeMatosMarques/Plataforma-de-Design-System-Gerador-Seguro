"""
Analisa templates HTML (Bootstrap/Tailwind) e extrai padrões de design.

Totalmente offline (BeautifulSoup + regex) — não usa IA.
"""
from __future__ import annotations

import re
from collections import Counter

from bs4 import BeautifulSoup


# Nomes de cores comuns em Tailwind/Bootstrap que aparecem em utilitários.
_COLOR_NAMES = (
    "primary|secondary|success|danger|warning|info|light|dark|"
    "slate|gray|zinc|neutral|stone|red|orange|amber|yellow|lime|green|emerald|"
    "teal|cyan|sky|blue|indigo|violet|purple|fuchsia|pink|rose"
)
_COLOR_RE = re.compile(rf"^(bg|text|border|ring)-({_COLOR_NAMES})(?:-(\d{{2,3}}))?$")
_SPACING_RE = re.compile(r"^(p|m|gap|space)([trblxy])?-(\d+(?:\.\d+)?|px|auto)$")
_TEXT_SIZE_RE = re.compile(r"^text-(xs|sm|base|lg|xl|[2-9]xl)$")
_FONT_FAMILY_RE = re.compile(r"font-family:\s*([^;]+)", re.IGNORECASE)


class TemplateAnalyzer:
    """Extrai cores, tipografia, espaçamentos e componentes de um HTML."""

    def __init__(self, html_content: str):
        self.soup = BeautifulSoup(html_content or "", "html.parser")
        self.classes: list[str] = self._extract_all_classes()

    def _extract_all_classes(self) -> list[str]:
        classes: list[str] = []
        for element in self.soup.find_all(class_=True):
            classes.extend(element.get("class", []))
        return classes

    # ------------------------------------------------------------------ #
    def analyze_colors(self) -> dict:
        """Agrupa utilitários de cor por família (primary/secondary/neutral/...)."""
        buckets: dict[str, list[str]] = {}
        for cls in self.classes:
            m = _COLOR_RE.match(cls)
            if not m:
                continue
            family = m.group(2)
            buckets.setdefault(family, [])
            if cls not in buckets[family]:
                buckets[family].append(cls)
        return buckets

    def analyze_spacing(self) -> dict:
        """Cria uma escala a partir dos espaçamentos numéricos mais usados."""
        counts: Counter[str] = Counter()
        for cls in self.classes:
            m = _SPACING_RE.match(cls)
            if m and m.group(3).replace(".", "").isdigit():
                counts[m.group(3)] += 1
        scale: dict[str, str] = {}
        for value, _ in counts.most_common(10):
            num = float(value)
            scale[f"spacing-{value}"] = f"{num * 0.25:g}rem"
        return scale

    def analyze_typography(self) -> dict:
        """Coleta fontes (de <style>) e frequência dos tamanhos de texto."""
        fonts: set[str] = set()
        for style in self.soup.find_all("style"):
            for match in _FONT_FAMILY_RE.findall(style.string or ""):
                fonts.add(match.strip())

        sizes: Counter[str] = Counter()
        for cls in self.classes:
            if _TEXT_SIZE_RE.match(cls):
                sizes[cls] += 1
        return {"families": sorted(fonts), "sizes": dict(sizes)}

    def identify_components(self) -> list[dict]:
        """Heurística simples para detectar componentes no template."""
        found: list[dict] = []

        def add(name, level, elements):
            if elements:
                found.append({"name": name, "level": level, "count": len(elements)})

        add("Button", "atom",
            self.soup.find_all(["button", "a"], class_=re.compile(r"btn|button")))
        add("Input", "atom",
            self.soup.find_all("input", class_=re.compile(r"form-control|input")))
        add("Card", "molecule", self.soup.find_all(class_=re.compile(r"card")))
        add("Navbar", "organism",
            self.soup.find_all(["nav", "header"], class_=re.compile(r"nav|header")))
        add("Footer", "organism", self.soup.find_all("footer"))
        return found

    def generate_design_system(self) -> dict:
        """Retorna a análise completa em um único dicionário."""
        return {
            "colors": self.analyze_colors(),
            "spacing": self.analyze_spacing(),
            "typography": self.analyze_typography(),
            "components": self.identify_components(),
        }
