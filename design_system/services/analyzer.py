"""
Analisa templates HTML (Bootstrap/Tailwind) e extrai padrões de design.

Totalmente offline (BeautifulSoup + regex) — não usa IA.

Se um `base_path` (pasta do arquivo HTML) for informado, o analisador também lê
os arquivos CSS ligados (`<link rel="stylesheet">`) que estejam no disco — é aí
que templates Bootstrap guardam as fontes e as cores da marca. Assim conseguimos
extrair uma paleta de cores real, que o HTML sozinho não tem.

Uma página só às vezes não mostra tudo que o site usa (um input só aparece em
"/contato", um card só em "/mapas"...). `MultiPageAnalyzer` + `discover_pages`
agregam o sinal de várias páginas do mesmo site antes de decidir a paleta,
tipografia e espaçamento finais — mesma ideia usada por ferramentas de extração
de sites (analisar a home + algumas páginas adicionais em vez de só uma).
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

# Quantas páginas o MultiPageAnalyzer analisa no máximo (home + demais).
MAX_PAGES = 6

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
# Paleta padrão do Tailwind CSS v3 (valores oficiais do tema). Usada para
# resolver classes utilitárias reais (ex.: bg-indigo-500) em hex, sem precisar
# minerar o CSS compilado — que carrega a paleta inteira do Tailwind (a maior
# parte não usada), tornando a mineração por frequência de hex pouco confiável
# em sites Tailwind nativos.
_TAILWIND_PALETTE = {
    "slate": {"50": "#f8fafc", "100": "#f1f5f9", "200": "#e2e8f0", "300": "#cbd5e1", "400": "#94a3b8", "500": "#64748b", "600": "#475569", "700": "#334155", "800": "#1e293b", "900": "#0f172a"},
    "gray": {"50": "#f9fafb", "100": "#f3f4f6", "200": "#e5e7eb", "300": "#d1d5db", "400": "#9ca3af", "500": "#6b7280", "600": "#4b5563", "700": "#374151", "800": "#1f2937", "900": "#111827"},
    "zinc": {"50": "#fafafa", "100": "#f4f4f5", "200": "#e4e4e7", "300": "#d4d4d8", "400": "#a1a1aa", "500": "#71717a", "600": "#52525b", "700": "#3f3f46", "800": "#27272a", "900": "#18181b"},
    "neutral": {"50": "#fafafa", "100": "#f5f5f5", "200": "#e5e5e5", "300": "#d4d4d4", "400": "#a3a3a3", "500": "#737373", "600": "#525252", "700": "#404040", "800": "#262626", "900": "#171717"},
    "stone": {"50": "#fafaf9", "100": "#f5f5f4", "200": "#e7e5e4", "300": "#d6d3d1", "400": "#a8a29e", "500": "#78716c", "600": "#57534e", "700": "#44403c", "800": "#292524", "900": "#1c1917"},
    "red": {"50": "#fef2f2", "100": "#fee2e2", "200": "#fecaca", "300": "#fca5a5", "400": "#f87171", "500": "#ef4444", "600": "#dc2626", "700": "#b91c1c", "800": "#991b1b", "900": "#7f1d1d"},
    "orange": {"50": "#fff7ed", "100": "#ffedd5", "200": "#fed7aa", "300": "#fdba74", "400": "#fb923c", "500": "#f97316", "600": "#ea580c", "700": "#c2410c", "800": "#9a3412", "900": "#7c2d12"},
    "amber": {"50": "#fffbeb", "100": "#fef3c7", "200": "#fde68a", "300": "#fcd34d", "400": "#fbbf24", "500": "#f59e0b", "600": "#d97706", "700": "#b45309", "800": "#92400e", "900": "#78350f"},
    "yellow": {"50": "#fefce8", "100": "#fef9c3", "200": "#fef08a", "300": "#fde047", "400": "#facc15", "500": "#eab308", "600": "#ca8a04", "700": "#a16207", "800": "#854d0e", "900": "#713f12"},
    "lime": {"50": "#f7fee7", "100": "#ecfccb", "200": "#d9f99d", "300": "#bef264", "400": "#a3e635", "500": "#84cc16", "600": "#65a30d", "700": "#4d7c0f", "800": "#3f6212", "900": "#365314"},
    "green": {"50": "#f0fdf4", "100": "#dcfce7", "200": "#bbf7d0", "300": "#86efac", "400": "#4ade80", "500": "#22c55e", "600": "#16a34a", "700": "#15803d", "800": "#166534", "900": "#14532d"},
    "emerald": {"50": "#ecfdf5", "100": "#d1fae5", "200": "#a7f3d0", "300": "#6ee7b7", "400": "#34d399", "500": "#10b981", "600": "#059669", "700": "#047857", "800": "#065f46", "900": "#064e3b"},
    "teal": {"50": "#f0fdfa", "100": "#ccfbf1", "200": "#99f6e4", "300": "#5eead4", "400": "#2dd4bf", "500": "#14b8a6", "600": "#0d9488", "700": "#0f766e", "800": "#115e59", "900": "#134e4a"},
    "cyan": {"50": "#ecfeff", "100": "#cffafe", "200": "#a5f3fc", "300": "#67e8f9", "400": "#22d3ee", "500": "#06b6d4", "600": "#0891b2", "700": "#0e7490", "800": "#155e75", "900": "#164e63"},
    "sky": {"50": "#f0f9ff", "100": "#e0f2fe", "200": "#bae6fd", "300": "#7dd3fc", "400": "#38bdf8", "500": "#0ea5e9", "600": "#0284c7", "700": "#0369a1", "800": "#075985", "900": "#0c4a6e"},
    "blue": {"50": "#eff6ff", "100": "#dbeafe", "200": "#bfdbfe", "300": "#93c5fd", "400": "#60a5fa", "500": "#3b82f6", "600": "#2563eb", "700": "#1d4ed8", "800": "#1e40af", "900": "#1e3a8a"},
    "indigo": {"50": "#eef2ff", "100": "#e0e7ff", "200": "#c7d2fe", "300": "#a5b4fc", "400": "#818cf8", "500": "#6366f1", "600": "#4f46e5", "700": "#4338ca", "800": "#3730a3", "900": "#312e81"},
    "violet": {"50": "#f5f3ff", "100": "#ede9fe", "200": "#ddd6fe", "300": "#c4b5fd", "400": "#a78bfa", "500": "#8b5cf6", "600": "#7c3aed", "700": "#6d28d9", "800": "#5b21b6", "900": "#4c1d95"},
    "purple": {"50": "#faf5ff", "100": "#f3e8ff", "200": "#e9d5ff", "300": "#d8b4fe", "400": "#c084fc", "500": "#a855f7", "600": "#9333ea", "700": "#7e22ce", "800": "#6b21a8", "900": "#581c87"},
    "fuchsia": {"50": "#fdf4ff", "100": "#fae8ff", "200": "#f5d0fe", "300": "#f0abfc", "400": "#e879f9", "500": "#d946ef", "600": "#c026d3", "700": "#a21caf", "800": "#86198f", "900": "#701a75"},
    "pink": {"50": "#fdf2f8", "100": "#fce7f3", "200": "#fbcfe8", "300": "#f9a8d4", "400": "#f472b6", "500": "#ec4899", "600": "#db2777", "700": "#be185d", "800": "#9d174d", "900": "#831843"},
    "rose": {"50": "#fff1f2", "100": "#ffe4e6", "200": "#fecdd3", "300": "#fda4af", "400": "#fb7185", "500": "#f43f5e", "600": "#e11d48", "700": "#be123c", "800": "#9f1239", "900": "#881337"},
}
_NEUTRAL_FAMILIES = {"slate", "gray", "zinc", "neutral", "stone"}

_GENERIC_FONTS = (
    "sans-serif", "serif", "monospace", "cursive", "system-ui", "inherit",
    # Fallbacks genéricos que o próprio Tailwind injeta em toda declaração de
    # fonte (ex.: font-family: ui-sans-serif, system-ui, ...) — não são fontes
    # de verdade, mas vazavam para a lista de "fontes encontradas".
    "ui-sans-serif", "ui-serif", "ui-monospace", "ui-rounded",
)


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
    # Cores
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

    def _color_class_counts(self) -> tuple[Counter, dict[str, Counter]]:
        """Contagem bruta (família -> nº de usos; família -> contagem por tom).

        Exposto separado de `_palette_from_classes()` para que o
        `MultiPageAnalyzer` possa somar a contagem de várias páginas antes de
        resolver a paleta final.
        """
        counts: Counter[str] = Counter()
        shade_counts: dict[str, Counter[str]] = {}
        for cls in self.classes:
            m = _COLOR_RE.match(cls)
            if not m:
                continue
            family = m.group(2)
            if family not in _TAILWIND_PALETTE:
                continue  # nomes semânticos (primary/secondary/...) sem hex fixo
            shade = m.group(3) if m.group(3) in _TAILWIND_PALETTE[family] else "500"
            counts[family] += 1
            shade_counts.setdefault(family, Counter())[shade] += 1
        return counts, shade_counts

    def _css_hex_counts(self) -> Counter:
        counts: Counter[str] = Counter()
        for m in _HEX_RE.finditer(self._css_text):
            counts[self._normalize_hex(m.group(0))] += 1
        return counts

    def analyze_palette(self) -> dict:
        """Monta uma paleta de cores. Tenta duas fontes, na ordem:

        1. Classes utilitárias Tailwind REAIS usadas no HTML (ex.: bg-indigo-500),
           resolvidas para hex via a paleta padrão do Tailwind (`_TAILWIND_PALETTE`).
           É o sinal mais confiável em sites Tailwind nativos — minerar hex do CSS
           compilado traria a paleta inteira do Tailwind, a maior parte não usada.
        2. Se não achar nenhuma classe reconhecida (Bootstrap, classes semânticas
           próprias, etc.), cai para o fallback anterior: cores hex mais frequentes
           no CSS ligado.

        Retorna {"primary": {...}, "secondary": {...}, "neutral": {...}} e a lista
        de cores mais frequentes encontradas (para o usuário escolher).
        """
        from_classes = self._palette_from_classes()
        if from_classes["palette"]:
            return from_classes
        return self._palette_from_css()

    def _palette_from_classes(self) -> dict:
        counts, shade_counts = self._color_class_counts()
        return self._resolve_class_palette(counts, shade_counts)

    def _palette_from_css(self) -> dict:
        return self._resolve_css_palette(self._css_hex_counts())

    @staticmethod
    def _resolve_class_palette(counts: Counter, shade_counts: dict[str, Counter]) -> dict:
        """Ranking por frequência real de uso das famílias Tailwind."""
        if not counts:
            return {"palette": {}, "found": []}

        def hex_for(family: str) -> str:
            shade = shade_counts[family].most_common(1)[0][0]
            return _TAILWIND_PALETTE[family][shade]

        ranked = [f for f, _ in counts.most_common()]
        brand_ranked = [f for f in ranked if f not in _NEUTRAL_FAMILIES]
        neutral_ranked = [f for f in ranked if f in _NEUTRAL_FAMILIES]

        palette: dict[str, dict] = {}
        if brand_ranked:
            palette["primary"] = {"500": hex_for(brand_ranked[0])}
            if len(brand_ranked) > 1:
                palette["secondary"] = {"500": hex_for(brand_ranked[1])}
        if neutral_ranked:
            palette["neutral"] = {"600": hex_for(neutral_ranked[0])}

        if not palette:
            # Só achou cores que nem são "marca" nem "neutra" reconhecida —
            # deixa vazio para cair no fallback de mineração de CSS.
            return {"palette": {}, "found": []}

        return {"palette": palette, "found": [hex_for(f) for f in ranked[:10]]}

    @classmethod
    def _resolve_css_palette(cls, counts: Counter) -> dict:
        """Fallback: cores hex mais frequentes no CSS ligado (ex.: Bootstrap)."""
        ranked = [c for c, _ in counts.most_common()]
        if not ranked:
            return {"palette": {}, "found": []}
        found = ranked[:10]

        # Candidatas de marca: exclui branco/preto e cinzas puros.
        brand = [c for c in ranked if c not in ("#ffffff", "#000000") and not cls._is_gray(c)]
        palette: dict[str, dict] = {}
        if brand:
            palette["primary"] = {"500": brand[0]}
            secondary = cls._distinct_hue(brand[0], brand[1:])
            if secondary:
                palette["secondary"] = {"500": secondary}
        # Neutro: uma cor escura encontrada (ou um cinza padrão).
        dark = next((c for c in ranked if cls._is_dark(c) and c != "#000000"), None)
        palette["neutral"] = {"600": dark or "#565656"}

        return {"palette": palette, "found": found}

    # ------------------------------------------------------------------ #
    # Espaçamento
    # ------------------------------------------------------------------ #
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

    def _spacing_class_counts(self) -> Counter:
        counts: Counter[str] = Counter()
        for cls in self.classes:
            m = _SPACING_RE.match(cls)
            if m and m.group(3).replace(".", "").isdigit():
                counts[m.group(3)] += 1
        return counts

    def _spacing_css_counts(self) -> Counter:
        counts: Counter[float] = Counter()
        for m in _SPACING_PROP_RE.finditer(self._css_text):
            for num, unit in _LENGTH_RE.findall(m.group(1)):
                value = float(num)
                if value == 0:
                    continue
                rem = value / 16 if unit == "px" else value  # em tratado como ~rem
                counts[round(rem, 3)] += 1
        return counts

    def _spacing_from_classes(self) -> dict:
        return self._resolve_class_spacing(self._spacing_class_counts())

    def _spacing_from_css(self) -> dict:
        return self._resolve_css_spacing(self._spacing_css_counts())

    @classmethod
    def _resolve_class_spacing(cls, counts: Counter) -> dict:
        if not counts:
            return {}
        rems = sorted({round(float(v) * 0.25, 3) for v, _ in counts.most_common(len(_SCALE_NAMES))})
        return cls._name_scale(rems)

    @classmethod
    def _resolve_css_spacing(cls, counts: Counter) -> dict:
        if not counts:
            return {}
        rems = sorted(v for v, _ in counts.most_common(len(_SCALE_NAMES)))
        return cls._name_scale(rems)

    @staticmethod
    def _name_scale(rems: list[float]) -> dict:
        """Nomeia valores rem (ascendentes) com tokens de escala xs..4xl."""
        return {name: f"{rem:g}rem" for name, rem in zip(_SCALE_NAMES, rems)}

    # ------------------------------------------------------------------ #
    # Tipografia e componentes
    # ------------------------------------------------------------------ #
    def _font_counts(self) -> Counter:
        text = self._css_text
        for style in self.soup.find_all("style"):
            text += "\n" + (style.string or "")

        counts: Counter[str] = Counter()
        for decl in _FONT_FAMILY_RE.findall(text):
            first = decl.split(",")[0].strip().strip("\"'")
            low = first.lower()
            if not first or low in _GENERIC_FONTS or any(ic in low for ic in _ICON_FONTS):
                continue
            counts[first] += 1
        return counts

    def analyze_typography(self) -> dict:
        """Fontes de <style> inline + dos CSS ligados (filtra fontes de ícone)."""
        families = [f for f, _ in self._font_counts().most_common()]
        sizes: Counter[str] = Counter()
        for cls in self.classes:
            if _TEXT_SIZE_RE.match(cls):
                sizes[cls] += 1
        return {"families": families, "sizes": dict(sizes)}

    def _component_counts(self) -> dict[str, dict]:
        """{"Button": {"level": "atom", "count": N}, ...}"""
        out: dict[str, dict] = {}

        def add(name, level, elements):
            if elements:
                out[name] = {"level": level, "count": len(elements)}

        add("Button", "atom",
            self.soup.find_all(["button", "a"], class_=re.compile(r"btn|button")))
        add("Input", "atom",
            self.soup.find_all("input", class_=re.compile(r"form-control|input")))
        add("Card", "molecule", self.soup.find_all(class_=re.compile(r"card")))
        add("Navbar", "organism",
            self.soup.find_all(["nav", "header"], class_=re.compile(r"nav|header")))
        add("Footer", "organism", self.soup.find_all("footer"))
        return out

    def identify_components(self) -> list[dict]:
        return [{"name": name, **info} for name, info in self._component_counts().items()]

    def generate_design_system(self) -> dict:
        palette_info = self.analyze_palette()
        return {
            "colors": self.analyze_colors(),           # classes Tailwind (se houver)
            "palette": palette_info["palette"],         # paleta hex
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


# ---------------------------------------------------------------------- #
# Descoberta de páginas irmãs no disco
# ---------------------------------------------------------------------- #
def discover_pages(anchor_path: str, max_pages: int = MAX_PAGES) -> list[str]:
    """A partir de um arquivo .html, descobre outras páginas do mesmo site:

    1. Outras páginas `.html`/`.htm` na MESMA pasta (ex.: templates Bootstrap
       com uma página por arquivo: about.html, contact.html ao lado do
       index.html).
    2. Subpastas com seu próprio `index.html`/`index.htm` (ex.: sites baixados
       por rota: .../mapas/index.html, .../contato/index.html) — sem supor
       nomes de pasta; qualquer subpasta com um index dentro conta.

    O arquivo âncora sempre entra primeiro (tratado como "home"). Resultado
    limitado a `max_pages` arquivos.
    """
    anchor_path = os.path.normpath(anchor_path)
    root_dir = os.path.dirname(anchor_path)
    pages = [anchor_path]
    seen = {anchor_path.lower()}

    try:
        entries = sorted(os.listdir(root_dir))
    except OSError:
        return pages

    # 1) outras páginas .html na mesma pasta
    for name in entries:
        if len(pages) >= max_pages:
            break
        full = os.path.normpath(os.path.join(root_dir, name))
        if full.lower() in seen or not os.path.isfile(full):
            continue
        if name.lower().endswith((".html", ".htm")):
            pages.append(full)
            seen.add(full.lower())

    # 2) subpastas com seu próprio index.html/index.htm
    if len(pages) < max_pages:
        for name in entries:
            if len(pages) >= max_pages:
                break
            full_dir = os.path.join(root_dir, name)
            if not os.path.isdir(full_dir):
                continue
            for idx_name in ("index.html", "index.htm"):
                idx_path = os.path.normpath(os.path.join(full_dir, idx_name))
                if os.path.isfile(idx_path) and idx_path.lower() not in seen:
                    pages.append(idx_path)
                    seen.add(idx_path.lower())
                    break

    return pages[:max_pages]


class MultiPageAnalyzer:
    """Agrega o sinal de várias páginas do mesmo site antes de decidir a
    paleta/tipografia/espaçamento/componentes finais.

    Uma página só às vezes não mostra tudo que o site usa — um input só
    aparece em "/contato", um card só em "/mapas". Analisar várias páginas e
    somar a frequência real de uso dá um sinal mais representativo do que
    analisar 1 arquivo isolado.
    """

    def __init__(self, page_paths: list[str]):
        self.page_paths = page_paths[:MAX_PAGES]
        self.analyzers: list[TemplateAnalyzer] = []
        self.failed: list[str] = []
        for path in self.page_paths:
            try:
                with open(path, "r", encoding="utf-8", errors="ignore") as f:
                    html = f.read()
            except OSError:
                self.failed.append(path)
                continue
            self.analyzers.append(TemplateAnalyzer(html, base_path=os.path.dirname(path)))

    def generate_design_system(self) -> dict:
        if not self.analyzers:
            return {
                "colors": {}, "palette": {}, "found_colors": [],
                "spacing": {}, "typography": {"families": [], "sizes": {}},
                "components": [], "pages_analyzed": [],
            }

        class_counts: Counter = Counter()
        shade_counts: dict[str, Counter] = {}
        css_hex_counts: Counter = Counter()
        spacing_class_counts: Counter = Counter()
        spacing_css_counts: Counter = Counter()
        font_counts: Counter = Counter()
        text_sizes: Counter = Counter()
        component_counts: dict[str, dict] = {}
        html_colors: dict[str, set] = {}

        for a in self.analyzers:
            c, s = a._color_class_counts()
            class_counts.update(c)
            for family, shade_ctr in s.items():
                shade_counts.setdefault(family, Counter()).update(shade_ctr)

            css_hex_counts.update(a._css_hex_counts())
            spacing_class_counts.update(a._spacing_class_counts())
            spacing_css_counts.update(a._spacing_css_counts())
            font_counts.update(a._font_counts())

            for cls in a.classes:
                if _TEXT_SIZE_RE.match(cls):
                    text_sizes[cls] += 1

            for name, info in a._component_counts().items():
                if name in component_counts:
                    component_counts[name]["count"] += info["count"]
                else:
                    component_counts[name] = dict(info)

            for family, classes in a.analyze_colors().items():
                html_colors.setdefault(family, set()).update(classes)

        palette_info = TemplateAnalyzer._resolve_class_palette(class_counts, shade_counts)
        if not palette_info["palette"]:
            palette_info = TemplateAnalyzer._resolve_css_palette(css_hex_counts)

        spacing = TemplateAnalyzer._resolve_class_spacing(spacing_class_counts)
        if not spacing:
            spacing = TemplateAnalyzer._resolve_css_spacing(spacing_css_counts)

        return {
            "colors": {family: sorted(classes) for family, classes in html_colors.items()},
            "palette": palette_info["palette"],
            "found_colors": palette_info["found"],
            "spacing": spacing,
            "typography": {
                "families": [f for f, _ in font_counts.most_common()],
                "sizes": dict(text_sizes),
            },
            "components": [{"name": name, **info} for name, info in component_counts.items()],
            "pages_analyzed": self.page_paths[: len(self.analyzers)],
        }
