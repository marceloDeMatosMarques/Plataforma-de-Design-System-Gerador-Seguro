from django.contrib import admin, messages
from django.shortcuts import redirect, render
from django.urls import path, reverse
from django.utils.html import format_html

from .models import Component, DesignSystem
from .services.analyzer import MultiPageAnalyzer, TemplateAnalyzer, discover_pages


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
            path("analyze/browse/", self.admin_site.admin_view(self.browse_view),
                 name="designsystem_browse"),
        ]
        return custom + urls

    def analyze_view(self, request):
        import os

        context = {
            **self.admin_site.each_context(request),
            "title": "Analisar Template",
            "opts": self.model._meta,
            # GET pode trazer ?path= (vindo do navegador de arquivos) para pré-preencher.
            "html_input": "",
            "path_input": request.GET.get("path", "").strip(),
            "aggregate": True,  # marcado por padrão na 1a visita
            "analysis": None,
        }

        if request.method == "POST":
            html = request.POST.get("html", "")
            path_input = request.POST.get("path", "").strip()
            aggregate = bool(request.POST.get("aggregate"))
            context["path_input"] = path_input
            context["aggregate"] = aggregate
            context["html_input"] = "" if path_input else html

            analysis = None
            pages_analyzed: list[str] = []

            if path_input and aggregate:
                # Agrega sinal de várias páginas do mesmo site (mesma pasta +
                # subpastas com index próprio) — uma página só às vezes não
                # mostra todos os componentes/cores que o site usa.
                pages_analyzed = discover_pages(path_input)
                analysis = MultiPageAnalyzer(pages_analyzed).generate_design_system()
            elif path_input:
                try:
                    with open(path_input, "r", encoding="utf-8", errors="ignore") as f:
                        html = f.read()
                    pages_analyzed = [path_input]
                    analysis = TemplateAnalyzer(
                        html, base_path=os.path.dirname(path_input)
                    ).generate_design_system()
                except OSError as exc:
                    messages.error(request, f"Não consegui abrir o arquivo: {exc}")
            elif html.strip():
                analysis = TemplateAnalyzer(html).generate_design_system()
            else:
                messages.warning(request, "Cole um HTML ou informe um caminho de arquivo válido.")

            if analysis is not None:
                analysis.setdefault("pages_analyzed", pages_analyzed)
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
                        color_palette=analysis["palette"],
                        market_references=pages_analyzed,
                    )
                    for comp in analysis["components"]:
                        Component.objects.get_or_create(
                            design_system=ds, name=comp["name"],
                            defaults={"atomic_level": comp.get("level", "atom")},
                        )
                    n_cores = len(analysis["palette"])
                    extra = (
                        f" (agregado de {len(pages_analyzed)} página(s))"
                        if len(pages_analyzed) > 1 else ""
                    )
                    messages.success(
                        request,
                        f"Design System '{ds.name}' criado com {len(analysis['components'])} "
                        f"componente(s) e {n_cores} cor(es) extraída(s){extra}. "
                        "Confira a paleta e ajuste os tons se quiser.",
                    )
                    return redirect(reverse("admin:design_system_designsystem_change", args=[ds.pk]))

        return render(request, "admin/design_system/analyze.html", context)

    def browse_view(self, request):
        """Navegador de arquivos no servidor (a máquina local) para achar um .html."""
        import os

        start = request.GET.get("dir", "").strip()
        current = os.path.normpath(start) if start else os.path.expanduser("~")

        dirs, files, error = [], [], None
        try:
            with os.scandir(current) as it:
                for entry in it:
                    try:
                        if entry.is_dir():
                            dirs.append((entry.name, os.path.join(current, entry.name)))
                        elif entry.is_file() and entry.name.lower().endswith((".html", ".htm")):
                            files.append((entry.name, os.path.join(current, entry.name)))
                    except OSError:
                        continue
        except OSError as exc:
            error = str(exc)

        atalhos = [
            ("🏠 Início", os.path.expanduser("~")),
            ("📄 Documentos", os.path.join(os.path.expanduser("~"), "Documents")),
        ]
        context = {
            **self.admin_site.each_context(request),
            "title": "Procurar arquivo HTML",
            "opts": self.model._meta,
            "current": current,
            "parent": os.path.dirname(current),
            "dirs": sorted(dirs, key=lambda x: x[0].lower()),
            "files": sorted(files, key=lambda x: x[0].lower()),
            "atalhos": atalhos,
            "error": error,
        }
        return render(request, "admin/design_system/browse.html", context)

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
