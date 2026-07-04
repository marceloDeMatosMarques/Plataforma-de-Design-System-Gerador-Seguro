"""
Converte classes Bootstrap para Tailwind (tabela estática).

Offline — não usa IA. Cobre os casos mais comuns; classes sem mapeamento são
mantidas como estão (v1). Sufixos dinâmicos (col-md-6, col-lg-4) têm entradas
explícitas nos casos frequentes.
"""
from __future__ import annotations

from bs4 import BeautifulSoup


class BootstrapToTailwindConverter:
    MAPPING: dict[str, str] = {
        # Layout
        "container": "max-w-7xl mx-auto px-4",
        "container-fluid": "w-full px-4",
        "row": "flex flex-wrap",
        "col": "flex-1",
        "col-md-6": "md:w-1/2",
        "col-md-4": "md:w-1/3",
        "col-lg-4": "lg:w-1/3",
        "col-lg-3": "lg:w-1/4",
        # Botões
        "btn": "px-4 py-2 rounded font-semibold transition-colors",
        "btn-primary": "bg-primary-500 text-white hover:bg-primary-600",
        "btn-secondary": "bg-secondary-500 text-white hover:bg-secondary-600",
        "btn-outline-primary": "border-2 border-primary-500 text-primary-500 hover:bg-primary-50",
        "btn-lg": "px-6 py-3 text-lg",
        "btn-sm": "px-3 py-1.5 text-sm",
        # Tipografia
        "lead": "text-lg text-neutral-600",
        "text-muted": "text-neutral-500",
        "text-center": "text-center",
        # Display / flex
        "d-flex": "flex",
        "d-none": "hidden",
        "d-block": "block",
        "justify-content-center": "justify-center",
        "justify-content-between": "justify-between",
        "align-items-center": "items-center",
        # Cards
        "card": "bg-white rounded-lg shadow-md overflow-hidden",
        "card-body": "p-6",
        "card-title": "text-xl font-semibold mb-2",
        "card-text": "text-neutral-600",
        # Formulários
        "form-control": (
            "w-full px-4 py-2 border-2 border-neutral-300 rounded-lg "
            "focus:outline-none focus:ring-2 focus:ring-primary-500"
        ),
        "form-label": "block text-sm font-medium text-neutral-700 mb-1",
        "form-group": "mb-4",
        # Cores utilitárias (Bootstrap → escala Tailwind do DS)
        "bg-primary": "bg-primary-500",
        "text-primary": "text-primary-500",
        "border-primary": "border-primary-500",
    }

    def convert(self, html: str) -> str:
        """Converte um trecho/documento HTML Bootstrap para Tailwind."""
        soup = BeautifulSoup(html or "", "html.parser")
        for element in soup.find_all(class_=True):
            new_classes: list[str] = []
            for cls in element.get("class", []):
                if cls in self.MAPPING:
                    new_classes.extend(self.MAPPING[cls].split())
                else:
                    new_classes.append(cls)
            element["class"] = new_classes
        return str(soup)

    def convert_file(self, input_path: str, output_path: str) -> None:
        with open(input_path, "r", encoding="utf-8") as f:
            html = f.read()
        with open(output_path, "w", encoding="utf-8") as f:
            f.write(self.convert(html))
