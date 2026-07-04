from django.contrib import admin, messages
from django.shortcuts import redirect, render
from django.urls import path, reverse
from django.utils.html import format_html

from .models import Component, DesignSystem
from .services.analyzer import TemplateAnalyzer


@admin.register(DesignSystem)
class DesignSystemAdmin(admin.ModelAdmin):
    list_display = ["name", "version", "framework", "component_count", "is_public", "created_at"]
    list_filter = ["framework", "is_public", "created_at"]
    search_fields = ["name", "description"]
    readonly_fields = ["created_at", "updated_at", "preview_colors"]
    # usa templates/admin/design_system/designsystem/change_list.html (botão "Analisar Template")
    change_list_template = "admin/design_system/designsystem/change_list.html"

    @admin.display(description="Componentes")
    def component_count(self, obj: DesignSystem) -> int:
        return obj.component_set.count()

    @admin.display(description="Preview de cores")
    def preview_colors(self, obj: DesignSystem):
        swatches = []
        for name, shades in (obj.color_palette or {}).items():
            if isinstance(shades, dict):
                color = shades.get("500") or next(iter(shades.values()), "#ccc")
            else:
                color = shades
            swatches.append(
                f'<div title="{name}" style="width:44px;height:44px;border-radius:6px;'
                f'border:1px solid #ccc;background:{color}"></div>'
            )
        return format_html(
            '<div style="display:flex;gap:8px;flex-wrap:wrap">{}</div>',
            format_html("".join(swatches)) if swatches else "—",
        )

    # --- Tela "Analisar Template" ------------------------------------------- #
    def get_urls(self):
        urls = super().get_urls()
        custom = [
            path("analyze/", self.admin_site.admin_view(self.analyze_view),
                 name="designsystem_analyze"),
        ]
        return custom + urls

    def analyze_view(self, request):
        context = {
            **self.admin_site.each_context(request),
            "title": "Analisar Template",
            "opts": self.model._meta,
            "html_input": "",
            "path_input": "",
            "analysis": None,
        }

        if request.method == "POST":
            html = request.POST.get("html", "")
            path_input = request.POST.get("path", "").strip()
            context["path_input"] = path_input

            # Se veio um caminho de arquivo e o textarea está vazio, lê o arquivo.
            if path_input and not html.strip():
                try:
                    with open(path_input, "r", encoding="utf-8", errors="ignore") as f:
                        html = f.read()
                except OSError as exc:
                    messages.error(request, f"Não consegui abrir o arquivo: {exc}")
                    html = ""

            context["html_input"] = html

            if html.strip():
                analysis = TemplateAnalyzer(html).generate_design_system()
                context["analysis"] = analysis

                if request.POST.get("action") == "create":
                    name = request.POST.get("ds_name", "").strip() or "Design System importado"
                    fonts = analysis["typography"]["families"]
                    ds = DesignSystem.objects.create(
                        name=self._unique_name(name),
                        typography={
                            "families": {"sans": fonts[0]} if fonts else {},
                            "sizes": {},
                        },
                        spacing=analysis["spacing"],
                        # Cores ficam vazias: a análise extrai apenas nomes de classe,
                        # não valores hex. Preencha a paleta manualmente depois.
                        color_palette={},
                        market_references=[path_input] if path_input else [],
                    )
                    for comp in analysis["components"]:
                        Component.objects.get_or_create(
                            design_system=ds, name=comp["name"],
                            defaults={"atomic_level": comp.get("level", "atom")},
                        )
                    messages.success(
                        request,
                        f"Design System '{ds.name}' criado com {len(analysis['components'])} "
                        "componente(s) identificado(s). Agora preencha a paleta de cores (hex).",
                    )
                    return redirect(reverse("admin:design_system_designsystem_change", args=[ds.pk]))
            else:
                messages.warning(request, "Cole um HTML ou informe um caminho de arquivo válido.")

        return render(request, "admin/design_system/analyze.html", context)

    @staticmethod
    def _unique_name(base: str) -> str:
        name, i = base, 2
        while DesignSystem.objects.filter(name=name).exists():
            name = f"{base} ({i})"
            i += 1
        return name


@admin.register(Component)
class ComponentAdmin(admin.ModelAdmin):
    list_display = ["name", "atomic_level", "design_system", "updated_at"]
    list_filter = ["atomic_level", "design_system"]
    search_fields = ["name"]
