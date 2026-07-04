"""Modelos de dados do Design System (padrões Atomic Design)."""
import uuid

from django.db import models


ATOMIC_LEVELS = [
    ("atom", "Atom"),
    ("molecule", "Molecule"),
    ("organism", "Organism"),
    ("template", "Template"),
    ("page", "Page"),
]


class DesignSystem(models.Model):
    """Design System completo seguindo padrões Atomic Design."""

    FRAMEWORKS = [
        ("tailwind", "Tailwind CSS"),
        ("bootstrap", "Bootstrap"),
    ]

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    name = models.CharField(max_length=200, unique=True)
    description = models.TextField(blank=True)
    version = models.CharField(max_length=20, default="1.0.0")

    # Tokens de design (JSONField nativo — compatível com SQLite e PostgreSQL)
    color_palette = models.JSONField(default=dict, blank=True, help_text="Paleta de cores completa")
    typography = models.JSONField(default=dict, blank=True, help_text="Fontes, tamanhos e pesos")
    spacing = models.JSONField(default=dict, blank=True, help_text="Escala de espaçamentos")

    framework = models.CharField(max_length=50, choices=FRAMEWORKS, default="tailwind")
    is_public = models.BooleanField(default=False)

    market_references = models.JSONField(
        default=list, blank=True, help_text="URLs de referências visuais do mercado"
    )

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["-created_at"]
        verbose_name = "Design System"
        verbose_name_plural = "Design Systems"

    def __str__(self) -> str:
        return f"{self.name} v{self.version}"

    def export_config(self) -> dict:
        """Exporta configuração no formato tailwind.config.js (theme.extend)."""
        return {
            "theme": {
                "extend": {
                    "colors": self.color_palette or {},
                    "fontFamily": (self.typography or {}).get("families", {}),
                    "fontSize": (self.typography or {}).get("sizes", {}),
                    "spacing": self.spacing or {},
                }
            }
        }


class Component(models.Model):
    """Componente base (template) pertencente a um Design System.

    Componentes específicos de um projeto ficam em projects.ProjectComponent.
    """

    design_system = models.ForeignKey(
        DesignSystem, on_delete=models.CASCADE, related_name="component_set"
    )
    name = models.CharField(max_length=100)
    atomic_level = models.CharField(max_length=20, choices=ATOMIC_LEVELS)
    code = models.TextField(blank=True, help_text="Código do componente")
    props = models.JSONField(default=dict, blank=True, help_text="Props e variantes")
    dependencies = models.ManyToManyField("self", blank=True, symmetrical=False)

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["atomic_level", "name"]
        unique_together = ["design_system", "name"]

    def __str__(self) -> str:
        return f"{self.name} ({self.get_atomic_level_display()})"
