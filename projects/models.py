"""Modelos do app de projetos do usuário."""
import uuid

from django.db import models

from design_system.models import ATOMIC_LEVELS, Component, DesignSystem


class PageTemplate(models.Model):
    """Template de página reutilizável entre projetos.

    Define uma página (rota, componentes exigidos, seções e integrações) que
    o PageGenerator adapta ao Design System de cada projeto. Alguns templates
    são obrigatórios em todos os projetos (`is_required=True`, ex.: login,
    profile, dashboard); outros são associados por tipo de projeto via
    `ProjectType.default_page_templates` (ex.: Blog List só entra em projetos
    de blog).
    """

    TEMPLATE_TYPES = [
        ("admin", "Administrativa"),
        ("public", "Pública"),
        ("auth", "Autenticação"),
    ]
    LAYOUT_TYPES = [
        ("single", "Página única (ex: Home, About)"),
        ("list", "Lista (ex: Blog, Products)"),
        ("detail", "Detalhe (ex: Post, Product)"),
    ]

    name = models.CharField(max_length=100)
    slug = models.SlugField(unique=True)
    template_type = models.CharField(max_length=20, choices=TEMPLATE_TYPES)
    layout_type = models.CharField(max_length=20, choices=LAYOUT_TYPES)

    required_components = models.JSONField(
        default=list, blank=True, help_text='Ex.: ["Button", "Input", "Card"]'
    )
    sections = models.JSONField(
        default=dict,
        blank=True,
        help_text=(
            'Ex.: {"header": {"components": ["Logo", "Navigation"]}, '
            '"main": {"components": ["Form", "Button"]}}'
        ),
    )
    integrations = models.JSONField(
        default=list,
        blank=True,
        help_text='Ex.: ["google_analytics", "stripe", "seo"]',
    )
    template_code = models.TextField(
        blank=True, help_text="Template Next.js/React base que será adaptado pela IA"
    )
    is_required = models.BooleanField(
        default=False,
        help_text="Se é obrigatória em todos os projetos (ex.: login, profile, dashboard)",
    )

    class Meta:
        ordering = ["template_type", "name"]
        verbose_name = "Template de Página"
        verbose_name_plural = "Templates de Página"

    def __str__(self) -> str:
        return f"{self.get_template_type_display()} - {self.name}"


class ProjectType(models.Model):
    """Tipo de projeto/serviço (dashboard, landing, etc.)."""

    name = models.CharField(max_length=100, unique=True)
    description = models.TextField(blank=True)
    icon = models.CharField(max_length=50, blank=True)

    required_components = models.JSONField(
        default=list, blank=True, help_text="Componentes obrigatórios (name + atomic_level)"
    )
    default_pages = models.JSONField(
        default=list, blank=True, help_text="Páginas criadas por padrão"
    )
    default_page_templates = models.ManyToManyField(
        PageTemplate,
        related_name="project_types",
        blank=True,
        help_text="Templates de página (PageTemplate) incluídos neste tipo de projeto",
    )

    def __str__(self) -> str:
        return self.name


class Project(models.Model):
    """Projeto do usuário."""

    TECH_STACKS = [
        ("nextjs", "Next.js + React"),
        ("react", "React + Vite"),
        ("django", "Django + Jinja2"),
        ("flask", "Flask + Jinja2"),
    ]

    STATUS = [
        ("draft", "Rascunho"),
        ("generating", "Gerando"),
        ("ready", "Pronto"),
        ("exported", "Exportado"),
    ]

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    name = models.CharField(max_length=200)
    slug = models.SlugField(unique=True)
    description = models.TextField(blank=True)

    project_type = models.ForeignKey(ProjectType, on_delete=models.PROTECT, related_name="projects")
    design_system = models.ForeignKey(DesignSystem, on_delete=models.PROTECT, related_name="projects")
    tech_stack = models.CharField(max_length=50, choices=TECH_STACKS)

    pages = models.JSONField(
        default=list,
        blank=True,
        help_text=(
            'Lista simples de nomes de página, ex.: ["Home", "About", "Contact"]. '
            "Se deixar em branco, herda automaticamente de default_pages do Tipo de "
            "Projeto ao salvar. É só informativo — quem gera páginas de verdade é o "
            "PageGenerator, a partir de PageTemplate (ver ProjectPage)."
        ),
    )

    status = models.CharField(max_length=20, choices=STATUS, default="draft")
    export_path = models.CharField(max_length=500, blank=True)

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["-created_at"]

    def __str__(self) -> str:
        return self.name


class ProjectComponent(models.Model):
    """Componente específico de um projeto (gerado ou customizado pela IA).

    Fica ligado ao Project — não polui o DesignSystem compartilhado e evita
    o conflito de unique_together=['design_system', 'name'].
    """

    project = models.ForeignKey(Project, on_delete=models.CASCADE, related_name="components")
    base_component = models.ForeignKey(
        Component,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="derived_components",
        help_text="Componente do DS que serviu de base (opcional)",
    )

    name = models.CharField(max_length=100)
    atomic_level = models.CharField(max_length=20, choices=ATOMIC_LEVELS)
    code = models.TextField(blank=True)
    props = models.JSONField(default=dict, blank=True)

    is_customized = models.BooleanField(
        default=False, help_text="Se foi modificado em relação ao base_component"
    )
    # Resultado da validação de Design System (preenchido pelo validator)
    validation = models.JSONField(default=dict, blank=True)

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        unique_together = ["project", "name"]
        ordering = ["atomic_level", "name"]

    def __str__(self) -> str:
        return f"{self.project.name} - {self.name}"


class ProjectPage(models.Model):
    """Página gerada para um projeto específico, a partir de um PageTemplate.

    O related_name do FK para Project é `generated_pages` (não `pages`) porque
    `Project.pages` já existe como um JSONField simples — usar o mesmo nome
    criaria conflito entre o campo e a relação reversa.
    """

    project = models.ForeignKey(Project, on_delete=models.CASCADE, related_name="generated_pages")
    template = models.ForeignKey(
        PageTemplate, on_delete=models.PROTECT, help_text="Template base usado"
    )

    route = models.CharField(max_length=200, help_text="Ex.: /admin/login, /blog/[slug]")
    generated_code = models.TextField(blank=True)

    components_used = models.ManyToManyField(
        ProjectComponent, related_name="used_in_pages", blank=True
    )
    custom_styles = models.JSONField(default=dict, blank=True)
    custom_logic = models.TextField(blank=True)

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        unique_together = ["project", "route"]
        ordering = ["route"]
        verbose_name = "Página Gerada"
        verbose_name_plural = "Páginas Geradas"

    def __str__(self) -> str:
        return f"{self.project.name} - {self.route}"


class ProjectExport(models.Model):
    """Histórico de exportações de um projeto."""

    project = models.ForeignKey(Project, on_delete=models.CASCADE, related_name="exports")
    tech_stack = models.CharField(max_length=50)
    export_path = models.CharField(max_length=500)
    succeeded = models.BooleanField(default=True)
    notes = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created_at"]

    def __str__(self) -> str:
        return f"Export {self.project.name} ({self.created_at:%Y-%m-%d %H:%M})"
