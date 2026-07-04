from django.contrib import admin, messages
from django.shortcuts import get_object_or_404, redirect
from django.urls import path, reverse
from django.utils.html import format_html

from .models import (
    PageTemplate, Project, ProjectComponent, ProjectExport, ProjectPage, ProjectType,
)


# --------------------------------------------------------------------------- #
# Helpers de exibição
# --------------------------------------------------------------------------- #
def _validation_badge(validation: dict):
    """Selo colorido de status de validação de um componente."""
    if not validation:
        return format_html('<span style="color:#888">— não gerado —</span>')
    if validation.get("is_valid"):
        return format_html(
            '<span style="background:#dcfce7;color:#166534;padding:2px 8px;'
            'border-radius:10px;font-weight:600">✓ Aderente ao DS</span>'
        )
    n = len(validation.get("violations", []))
    return format_html(
        '<span style="background:#fee2e2;color:#991b1b;padding:2px 8px;'
        'border-radius:10px;font-weight:600">✗ {} violação(ões)</span>', n
    )


@admin.register(ProjectType)
class ProjectTypeAdmin(admin.ModelAdmin):
    list_display = ["name", "icon"]
    search_fields = ["name"]
    filter_horizontal = ["default_page_templates"]


@admin.register(PageTemplate)
class PageTemplateAdmin(admin.ModelAdmin):
    list_display = ["name", "template_type", "layout_type", "is_required"]
    list_filter = ["template_type", "layout_type", "is_required"]
    search_fields = ["name", "slug"]
    prepopulated_fields = {"slug": ("name",)}
    fieldsets = (
        ("Informações básicas", {
            "fields": ("name", "slug", "template_type", "layout_type", "is_required"),
        }),
        ("Estrutura", {
            "fields": ("required_components", "sections", "integrations"),
        }),
        ("Template", {"fields": ("template_code",), "classes": ("collapse",)}),
    )


# --------------------------------------------------------------------------- #
# Componentes de projeto
# --------------------------------------------------------------------------- #
class ProjectComponentInline(admin.TabularInline):
    model = ProjectComponent
    extra = 0
    fields = ["name", "atomic_level", "is_customized", "validation_status"]
    readonly_fields = ["validation_status"]
    show_change_link = True

    @admin.display(description="Validação")
    def validation_status(self, obj: ProjectComponent):
        return _validation_badge(obj.validation)


@admin.register(ProjectComponent)
class ProjectComponentAdmin(admin.ModelAdmin):
    list_display = ["name", "atomic_level", "project", "validation_status", "updated_at"]
    list_filter = ["atomic_level", "is_customized", "project"]
    search_fields = ["name"]
    readonly_fields = ["validation_status", "violations_detail", "code_preview",
                       "created_at", "updated_at"]
    fieldsets = (
        (None, {"fields": ("project", "name", "atomic_level", "base_component", "is_customized")}),
        ("Validação (Design System)", {"fields": ("validation_status", "violations_detail")}),
        ("Código", {"fields": ("code_preview", "code", "props")}),
        ("Metadados", {"classes": ("collapse",), "fields": ("created_at", "updated_at")}),
    )

    @admin.display(description="Validação")
    def validation_status(self, obj: ProjectComponent):
        return _validation_badge(obj.validation)

    @admin.display(description="Detalhe das violações")
    def violations_detail(self, obj: ProjectComponent):
        violations = (obj.validation or {}).get("violations", [])
        if not violations:
            return format_html('<span style="color:#166534">Nenhuma violação. ✓</span>')
        rows = "".join(
            format_html(
                '<li><code style="background:#fee2e2;padding:1px 6px;border-radius:4px">{}</code>'
                ' <b>{}</b> — {}</li>',
                v.get("found", ""), v.get("type", ""), v.get("message", ""),
            )
            for v in violations
        )
        return format_html('<ul style="margin:0;padding-left:18px">{}</ul>', format_html(rows))

    @admin.display(description="Prévia do código")
    def code_preview(self, obj: ProjectComponent):
        return format_html(
            '<pre style="background:#0f172a;color:#e2e8f0;padding:12px;border-radius:8px;'
            'max-height:320px;overflow:auto">{}</pre>', obj.code or "(vazio)"
        )


# --------------------------------------------------------------------------- #
# Projeto — com botões Gerar / Exportar
# --------------------------------------------------------------------------- #
class ProjectPageInline(admin.TabularInline):
    model = ProjectPage
    extra = 0
    fields = ["route", "template"]
    show_change_link = True
    can_delete = False


@admin.register(Project)
class ProjectAdmin(admin.ModelAdmin):
    list_display = ["name", "project_type", "tech_stack", "status_badge", "actions_column", "created_at"]
    list_filter = ["status", "tech_stack", "project_type"]
    search_fields = ["name", "description"]
    prepopulated_fields = {"slug": ("name",)}
    readonly_fields = ["status", "export_path", "created_at", "updated_at", "actions_column"]
    inlines = [ProjectComponentInline, ProjectPageInline]
    fieldsets = (
        ("Informações", {"fields": ("name", "slug", "description", "project_type")}),
        ("Configuração técnica", {"fields": ("design_system", "tech_stack", "pages")}),
        ("Status e ações", {"fields": ("status", "export_path", "actions_column")}),
        ("Metadados", {"classes": ("collapse",), "fields": ("created_at", "updated_at")}),
    )

    def save_model(self, request, obj, form, change):
        # Se o usuário não preencheu 'pages', herda de default_pages do Tipo de
        # Projeto escolhido — evita a caixa JSON vazia sem exemplo nenhum.
        if not obj.pages and obj.project_type_id:
            obj.pages = obj.project_type.default_pages or []
        super().save_model(request, obj, form, change)

    # --- URLs customizadas -------------------------------------------------- #
    def get_urls(self):
        urls = super().get_urls()
        custom = [
            path("<uuid:object_id>/generate/", self.admin_site.admin_view(self.generate_view),
                 name="projects_project_generate"),
            path("<uuid:object_id>/export/", self.admin_site.admin_view(self.export_view),
                 name="projects_project_export"),
        ]
        return custom + urls

    def generate_view(self, request, object_id):
        project = get_object_or_404(Project, pk=object_id)
        from agents.services.agent_manager import AgentManager

        result = AgentManager().generate_project(project)
        if not result["ok"]:
            messages.error(request, f"Falha ao gerar: {result['error']}")
            return redirect(reverse("admin:projects_project_change", args=[object_id]))

        messages.success(
            request,
            f"{result['generated']} componente(s) gerado(s). "
            f"Todos aderentes ao DS: {'sim' if result['all_valid'] else 'NÃO — verifique as violações'}.",
        )
        if not result["all_valid"]:
            messages.warning(request, "Alguns componentes têm violações — abra cada um para ver os detalhes.")

        # Páginas: obrigatórias (login/profile/dashboard/...) + as do tipo de
        # projeto (Home/About/... numa Landing Page, Blog List/Detail num Blog).
        from projects.services.page_generator import PageGenerator

        try:
            pages = PageGenerator(project).generate_all_pages()
            messages.success(request, f"{len(pages)} página(s) gerada(s).")
        except Exception as exc:  # noqa: BLE001
            messages.error(request, f"Componentes gerados, mas falhou ao gerar páginas: {exc}")

        return redirect(reverse("admin:projects_project_change", args=[object_id]))

    def export_view(self, request, object_id):
        project = get_object_or_404(Project, pk=object_id)
        if project.status not in {"ready", "exported"}:
            messages.error(request, "Gere os componentes antes de exportar.")
            return redirect(reverse("admin:projects_project_change", args=[object_id]))
        from design_system.services.exporter import ProjectExporter

        try:
            path = ProjectExporter(project).export()
            messages.success(request, f"Projeto exportado para: {path}")
        except Exception as exc:  # noqa: BLE001
            messages.error(request, f"Erro ao exportar: {exc}")
        return redirect(reverse("admin:projects_project_change", args=[object_id]))

    # --- Colunas visuais ---------------------------------------------------- #
    @admin.display(description="Status")
    def status_badge(self, obj: Project):
        colors = {
            "draft": ("#e5e7eb", "#374151"), "generating": ("#fef9c3", "#854d0e"),
            "ready": ("#dbeafe", "#1e40af"), "exported": ("#dcfce7", "#166534"),
        }
        bg, fg = colors.get(obj.status, ("#e5e7eb", "#374151"))
        return format_html(
            '<span style="background:{};color:{};padding:2px 10px;border-radius:10px;'
            'font-weight:600">{}</span>', bg, fg, obj.get_status_display()
        )

    @admin.display(description="Ações")
    def actions_column(self, obj: Project):
        if not obj.pk:
            return "—"
        gen = reverse("admin:projects_project_generate", args=[obj.pk])
        exp = reverse("admin:projects_project_export", args=[obj.pk])
        can_export = obj.status in {"ready", "exported"}
        exp_btn = (
            format_html('<a class="button" href="{}">Exportar</a>', exp) if can_export
            else format_html('<span style="color:#9ca3af" title="Gere primeiro">Exportar</span>')
        )
        return format_html(
            '<a class="button" style="background:#2563eb;color:#fff" href="{}">Gerar</a>&nbsp;{}',
            gen, exp_btn,
        )


@admin.register(ProjectPage)
class ProjectPageAdmin(admin.ModelAdmin):
    list_display = ["project", "route", "template", "created_at"]
    list_filter = ["template__template_type", "project"]
    search_fields = ["project__name", "route"]
    readonly_fields = ["code_preview", "created_at", "updated_at"]
    filter_horizontal = ["components_used"]
    fieldsets = (
        (None, {"fields": ("project", "template", "route")}),
        ("Código gerado", {"fields": ("code_preview", "generated_code")}),
        ("Customizações", {"classes": ("collapse",), "fields": ("custom_styles", "custom_logic")}),
        ("Componentes usados", {"fields": ("components_used",)}),
        ("Metadados", {"classes": ("collapse",), "fields": ("created_at", "updated_at")}),
    )

    @admin.display(description="Prévia do código")
    def code_preview(self, obj: ProjectPage):
        return format_html(
            '<pre style="background:#0f172a;color:#e2e8f0;padding:12px;border-radius:8px;'
            'max-height:320px;overflow:auto">{}</pre>', obj.generated_code or "(vazio)"
        )


@admin.register(ProjectExport)
class ProjectExportAdmin(admin.ModelAdmin):
    list_display = ["project", "tech_stack", "succeeded", "created_at"]
    list_filter = ["succeeded", "tech_stack"]
    readonly_fields = ["created_at"]
