"""
Analisa templates HTML (Bootstrap/Tailwind) e extrai padrões de design.

Totalmente offline (BeautifulSoup + regex) — não usa IA.

Se um `base_path` (pasta do arquivo HTML) for informado, o analisador também lê
os arquivos CSS ligados (`<link rel="stylesheet">`) que estejam no disco — é aí
que templates Bootstrap guardam as fontes e as cores da marca. Assim conseguimos
extrair uma paleta de cores real, que o HTML sozinho não tem.
"""
from __future__ import annotations

import colorsys
import os
import re
from collections import Counter

from bs4 import BeautifulSoup


_COLOR_NAMES = (
    "primary|secondary|success|danger|warning|info|light|dark|"
    "slate|gray|zinc|neutral|stone|red|orange|amber|yellow|lime|green|emerald|"
    "teal|cyan|sky|blue|indigo|violet|purple|fuchsia|pink|rose"
)
_COLOR_RE = re.compile(rf"^(bg|text|border|ring)-({_COLOR_NAMES})(?:-(\d{{2,3}}))?$")
_SPACING_RE = re.compile(r"^(p|m|gap|space)([trblxy])?-(\d+(?:\.\d+)?|px|auto)$")
_TEXT_SIZE_RE = re.compile(r"^text-(xs|sm|base|lg|xl|[2-9]xl)$")
_FONT_FAMILY_RE = re.compile(r"font-family:\s*([^;}]+)", re.IGNORECASE)
_HEX_RE = re.compile(r"#([0-9a-fA-F]{6}|[0-9a-fA-F]{3})\b")
# Declarações de padding/margin no CSS (para templates que não usam classes
# utilitárias, ex.: Bootstrap com classes semânticas próprias como
# "hs_header_add_wrapper" em vez de "p-3"/"mt-4").
_SPACING_PROP_RE = re.compile(
    r"\b(?:margin|padding)(?:-(?:top|bottom|left|right))?\s*:\s*([^;{}]+);",
    re.IGNORECASE,
)
_LENGTH_RE = re.compile(r"(\d+(?:\.\d+)?)(px|rem|em)\b")
_SCALE_NAMES = ("xs", "sm", "md", "lg", "xl", "2xl", "3xl", "4xl")

# CSS de bibliotecas — ignorados na extração de fontes/cores da marca.
_VENDOR_CSS = (
    "bootstrap", "font-awesome", "fontawesome", "animate", "owl", "magnific",
    "reset", "normalize", "flaticon", "datepicker", "jquery", "slick", "swiper",
    "glyphicon", "icomoon", "aos", "lightbox", "fancybox", "select2", "nice-select",
)
# Nomes de "fonte" que são ícones, não texto.
_ICON_FONTS = (
    "flaticon", "fontawesome", "font awesome", "glyphicon", "icomoon",
    "material icons", "themify", "simple-line-icons", "ionicons", "bootstrap-icons",
)
_GENERIC_FONTS = ("sans-serif", "serif", "monospace", "cursive", "system-ui", "inherit")


class TemplateAnalyzer:
    def __init__(self, html_content: str, base_path: str | None = None):
        self.soup = BeautifulSoup(html_content or "", "html.parser")
        self.base_path = base_path
        self.classes: list[str] = self._extract_all_classes()
        self._css_text: str = self._load_linked_css()

    def _extract_all_classes(self) -> list[str]:
        classes: list[str] = []
        for element in self.soup.find_all(class_=True):
            classes.extend(element.get("class", []))
        return classes

    # ------------------------------------------------------------------ #
    # Leitura dos CSS ligados (só quando temos o caminho no disco)
    # ------------------------------------------------------------------ #
    def _load_linked_css(self) -> str:
        if not self.base_path or not os.path.isdir(self.base_path):
            return ""
        parts: list[str] = []
        for link in self.soup.find_all("link", rel=lambda v: v and "stylesheet" in v):
            href = (link.get("href") or "").strip()
            if not href or href.startswith(("http://", "https://", "//")):
                continue
            fname = os.path.basename(href).lower()
            if any(v in fname for v in _VENDOR_CSS):
                continue  # pula CSS de biblioteca
            path = os.path.normpath(os.path.join(self.base_path, href))
            try:
                if os.path.isfile(path) and os.path.getsize(path) < 3_000_000:
                    with open(path, "r", encoding="utf-8", errors="ignore") as f:
                        parts.append(f.read())
            except OSError:
                continue
        return "\n".join(parts)

    # ------------------------------------------------------------------ #
    def analyze_colors(self) -> dict:
        """Utilitários de cor no HTML agrupados por família (para Tailwind)."""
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

    def analyze_palette(self) -> dict:
        """Monta uma paleta de cores (hex) a partir dos CSS ligados.

        Retorna {"primary": {...}, "secondary": {...}, "neutral": {...}} e a lista
        de cores mais frequentes encontradas (para o usuário escolher).
        """
        if not self._css_text:
            return {"palette": {}, "found": []}

        counts: Counter[str] = Counter()
        for m in _HEX_RE.finditer(self._css_text):
            counts[self._normalize_hex(m.group(0))] += 1

        ranked = [c for c, _ in counts.most_common()]
        found = ranked[:10]

        # Candidatas de marca: exclui branco/preto e cinzas puros.
        brand = [c for c in ranked if c not in ("#ffffff", "#000000") and not self._is_gray(c)]
        palette: dict[str, dict] = {}
        if brand:
            palette["primary"] = {"500": brand[0]}
            secondary = self._distinct_hue(brand[0], brand[1:])
            if secondary:
                palette["secondary"] = {"500": secondary}
        # Neutro: uma cor escura encontrada (ou um cinza padrão).
        dark = next((c for c in ranked if self._is_dark(c) and c != "#000000"), None)
        palette["neutral"] = {"600": dark or "#565656"}

        return {"palette": palette, "found": found}

    def analyze_spacing(self) -> dict:
        """Escala de espaçamentos.

        Primeiro tenta achar classes utilitárias no HTML (`p-4`, `mt-3`, estilo
        Tailwind/Bootstrap-utility). Se não encontrar nada — comum em templates
        Bootstrap com classes semânticas próprias (`hs_header_wrapper`, etc.) —
        cai para extrair os valores de `padding`/`margin` mais usados no CSS.
        """
        scale = self._spacing_from_classes()
        if scale:
            return scale
        return self._spacing_from_css()

    def _spacing_from_classes(self) -> dict:
        counts: Counter[str] = Counter()
        for cls in self.classes:
            m = _SPACING_RE.match(cls)
            if m and m.group(3).replace(".", "").isdigit():
                counts[m.group(3)] += 1
        if not counts:
            return {}
        rems = sorted({round(float(v) * 0.25, 3) for v, _ in counts.most_common(len(_SCALE_NAMES))})
        return self._name_scale(rems)

    def _spacing_from_css(self) -> dict:
        if not self._css_text:
            return {}
        counts: Counter[float] = Counter()
        for m in _SPACING_PROP_RE.finditer(self._css_text):
            for num, unit in _LENGTH_RE.findall(m.group(1)):
                value = float(num)
                if value == 0:
                    continue
                rem = value / 16 if unit == "px" else value  # em tratado como ~rem
                counts[round(rem, 3)] += 1
        if not counts:
            return {}
        rems = sorted(v for v, _ in counts.most_common(len(_SCALE_NAMES)))
        return self._name_scale(rems)

    @staticmethod
    def _name_scale(rems: list[float]) -> dict:
        """Nomeia valores rem (ascendentes) com tokens de escala xs..4xl."""
        return {name: f"{rem:g}rem" for name, rem in zip(_SCALE_NAMES, rems)}

    def analyze_typography(self) -> dict:
        """Fontes de <style> inline + dos CSS ligados (filtra fontes de ícone)."""
        text = self._css_text
        for style in self.soup.find_all("style"):
            text += "\n" + (style.string or "")

        primeiro_de_cada: Counter[str] = Counter()
        for decl in _FONT_FAMILY_RE.findall(text):
            first = decl.split(",")[0].strip().strip("\"'")
            low = first.lower()
            if not first or low in _GENERIC_FONTS or any(ic in low for ic in _ICON_FONTS):
                continue
            primeiro_de_cada[first] += 1

        families = [f for f, _ in primeiro_de_cada.most_common()]
        sizes: Counter[str] = Counter()
        for cls in self.classes:
            if _TEXT_SIZE_RE.match(cls):
                sizes[cls] += 1
        return {"families": families, "sizes": dict(sizes)}

    def identify_components(self) -> list[dict]:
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
        palette_info = self.analyze_palette()
        return {
            "colors": self.analyze_colors(),           # classes Tailwind (se houver)
            "palette": palette_info["palette"],         # paleta hex (do CSS)
            "found_colors": palette_info["found"],      # cores mais usadas
            "spacing": self.analyze_spacing(),
            "typography": self.analyze_typography(),
            "components": self.identify_components(),
        }

    # ------------------------------------------------------------------ #
    # Utilidades de cor
    # ------------------------------------------------------------------ #
    @staticmethod
    def _normalize_hex(h: str) -> str:
        h = h.lower().lstrip("#")
        if len(h) == 3:
            h = "".join(c * 2 for c in h)
        return "#" + h

    @staticmethod
    def _rgb(h: str) -> tuple[int, int, int]:
        h = h.lstrip("#")
        return int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16)

    @classmethod
    def _is_gray(cls, h: str, tol: int = 12) -> bool:
        r, g, b = cls._rgb(h)
        return max(r, g, b) - min(r, g, b) <= tol

    @classmethod
    def _is_dark(cls, h: str) -> bool:
        r, g, b = cls._rgb(h)
        return (r + g + b) / 3 < 96

    @classmethod
    def _hue(cls, h: str) -> float:
        r, g, b = (v / 255 for v in cls._rgb(h))
        return colorsys.rgb_to_hsv(r, g, b)[0] * 360

    @classmethod
    def _distinct_hue(cls, base: str, candidates: list[str], min_diff: float = 25.0):
        base_h = cls._hue(base)
        for c in candidates:
            diff = abs(cls._hue(c) - base_h)
            diff = min(diff, 360 - diff)
            if diff >= min_diff:
                return c
        return candidates[0] if candidates else None
