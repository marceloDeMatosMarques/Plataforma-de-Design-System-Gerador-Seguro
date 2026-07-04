"""
Gera as páginas de um projeto a partir dos PageTemplate aplicáveis.

Duas fontes de templates, sempre combinadas:
  1. Templates obrigatórios (`PageTemplate.is_required=True`) — ex.: login,
     profile, dashboard, logout, settings. Entram em TODO projeto.
  2. Templates do tipo de projeto (`project.project_type.default_page_templates`)
     — ex.: Home/About/Pricing/Contact numa Landing Page; Blog List/Detail
     num Blog.

O trabalho de fato (montar prompt, chamar IA, extrair código) é feito pelo
AgentManager — este service só orquestra: garante os componentes que a página
precisa, pede a página pronta, e persiste o resultado como ProjectPage.
"""
from __future__ import annotations

from agents.services.agent_manager import AgentManager
from projects.models import PageTemplate, ProjectComponent, ProjectPage

# Rotas conhecidas por nome de template. O que não estiver aqui cai no
# fallback "/<slug-do-template>".
_ROUTE_MAP = {
    "Login": "/admin/login",
    "Logout": "/admin/logout",
    "Profile": "/admin/profile",
    "Settings": "/admin/settings",
    "Dashboard": "/admin/dashboard",
    "Home": "/",
    "About": "/about",
    "Contact": "/contact",
    "Pricing": "/pricing",
    "Blog List": "/blog",
    "Blog Detail": "/blog/[slug]",
    "Product List": "/products",
    "Product Detail": "/products/[slug]",
    "Service List": "/services",
    "Service Detail": "/services/[slug]",
    "Case List": "/cases",
    "Case Detail": "/cases/[slug]",
}


class PageGenerator:
    def __init__(self, project):
        self.project = project
        self.design_system = project.design_system
        self.manager = AgentManager(design_system=self.design_system, project=project)

    # ------------------------------------------------------------------ #
    def applicable_templates(self) -> list[PageTemplate]:
        """Templates obrigatórios + os do tipo de projeto, sem duplicar."""
        required = PageTemplate.objects.filter(is_required=True)
        from_type = self.project.project_type.default_page_templates.all()
        seen: dict[int, PageTemplate] = {t.pk: t for t in required}
        for t in from_type:
            seen[t.pk] = t
        return sorted(seen.values(), key=lambda t: (t.template_type, t.name))

    def generate_all_pages(self) -> list[ProjectPage]:
        return [self.generate_page(template) for template in self.applicable_templates()]

    def generate_page(self, template: PageTemplate) -> ProjectPage:
        self._ensure_components(template.required_components)

        result = self.manager.generate_page(self.project, template)

        route = self._route_for(template)
        page, _ = ProjectPage.objects.update_or_create(
            project=self.project, route=route,
            defaults={"template": template, "generated_code": result["code"]},
        )
        used = ProjectComponent.objects.filter(
            project=self.project, name__in=template.required_components
        )
        page.components_used.set(used)
        return page

    # ------------------------------------------------------------------ #
    def _ensure_components(self, component_names: list[str]) -> None:
        """Gera (se faltar) cada componente que a página exige. Componentes
        já existentes no projeto NÃO são regenerados (ver AgentManager.ensure_component)."""
        for name in component_names:
            self.manager.ensure_component(self.project, name, atomic_level="atom")

    def _route_for(self, template: PageTemplate) -> str:
        return _ROUTE_MAP.get(template.name, f"/{template.slug}")
