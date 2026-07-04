"""
Gera (e opcionalmente exporta) um projeto usando os agentes de IA.

Uso:
    python manage.py generate_project <slug> [--export]

Roda de forma síncrona, fora do request HTTP. Respeita o modo mock.
"""
from django.core.management.base import BaseCommand, CommandError

from agents.services.agent_manager import AgentManager
from projects.models import Project


class Command(BaseCommand):
    help = "Gera os componentes obrigatórios de um projeto (e opcionalmente exporta)."

    def add_arguments(self, parser):
        parser.add_argument("slug", help="Slug do projeto a gerar")
        parser.add_argument("--export", action="store_true", help="Exporta após gerar")

    def handle(self, *args, **options):
        slug = options["slug"]
        try:
            project = Project.objects.get(slug=slug)
        except Project.DoesNotExist:
            raise CommandError(f"Projeto '{slug}' não encontrado.")

        self.stdout.write(f"Gerando componentes de '{project.name}'...")
        result = AgentManager().generate_project(project)

        if not result["ok"]:
            raise CommandError(f"Falha ao gerar: {result['error']}")

        self.stdout.write(self.style.SUCCESS(
            f"Gerados {result['generated']} componentes "
            f"(todos válidos: {result['all_valid']})."
        ))
        for c in result["components"]:
            flag = "OK" if c["is_valid"] else f"{c['violations']} violação(ões)"
            self.stdout.write(f"  - {c['name']}: {flag}")

        if options["export"]:
            from design_system.services.exporter import ProjectExporter

            path = ProjectExporter(project).export()
            self.stdout.write(self.style.SUCCESS(f"Exportado para: {path}"))
