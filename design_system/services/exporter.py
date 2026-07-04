"""
Exporta um projeto pronto (Next.js) para a pasta exports/<slug>/.

Offline — usa os ProjectComponent já gerados. Registra um ProjectExport.
"""
from __future__ import annotations

import json
from pathlib import Path

from django.conf import settings


class ProjectExporter:
    def __init__(self, project):
        self.project = project
        self.ds = project.design_system
        base = getattr(settings, "EXPORTS_DIR", Path("exports"))
        self.export_path = Path(base) / project.slug

    # ------------------------------------------------------------------ #
    def export(self) -> str:
        """Escolhe o exportador conforme a tech_stack do projeto."""
        if self.project.tech_stack in {"nextjs", "react"}:
            path = self.export_nextjs()
        else:
            path = self.export_generic()
        self._record(path)
        return path

    def export_nextjs(self) -> str:
        self._create_structure([
            "src/components/atoms", "src/components/molecules",
            "src/components/organisms", "src/components/templates",
            "src/app", "src/styles", "public", "docs",
        ])
        self._write_json("tailwind.config.json", {
            "content": ["./src/**/*.{js,ts,jsx,tsx,mdx}"],
            "theme": {"extend": self.ds.export_config()["theme"]["extend"]},
            "plugins": [],
        })
        self._write("tailwind.config.js",
                    "module.exports = require('./tailwind.config.json');\n")
        self._write_json("package.json", {
            "name": self.project.slug,
            "version": "1.0.0",
            "description": self.project.description,
            "scripts": {"dev": "next dev", "build": "next build",
                        "start": "next start", "lint": "next lint"},
            "dependencies": {"next": "^14.0.0", "react": "^18.2.0", "react-dom": "^18.2.0"},
            "devDependencies": {
                "tailwindcss": "^3.4.0", "autoprefixer": "^10.4.0",
                "postcss": "^8.4.0", "@types/react": "^18.2.0", "typescript": "^5.0.0",
            },
        })
        self._export_components()
        self._write("README.md", self._readme())
        return str(self.export_path)

    def export_generic(self) -> str:
        """Fallback simples para stacks não-JS: exporta o DS e os componentes."""
        self._create_structure(["design-system", "components"])
        self._write_json("design-system/tokens.json", self.ds.export_config())
        self._export_components(subdir="components")
        self._write("README.md", self._readme())
        return str(self.export_path)

    # ------------------------------------------------------------------ #
    def _create_structure(self, folders: list[str]) -> None:
        for folder in folders:
            (self.export_path / folder).mkdir(parents=True, exist_ok=True)

    def _write(self, rel: str, content: str) -> None:
        path = self.export_path / rel
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(content, encoding="utf-8")

    def _write_json(self, rel: str, data: dict) -> None:
        self._write(rel, json.dumps(data, indent=2, ensure_ascii=False))

    def _export_components(self, subdir: str = "src/components") -> None:
        for comp in self.project.components.all():
            folder = self.export_path / subdir / f"{comp.atomic_level}s"
            folder.mkdir(parents=True, exist_ok=True)
            (folder / f"{comp.name}.tsx").write_text(comp.code or "", encoding="utf-8")

    def _list_components(self, level: str) -> str:
        names = self.project.components.filter(atomic_level=level).values_list("name", flat=True)
        return "\n".join(f"- {n}" for n in names) or "- (nenhum)"

    def _readme(self) -> str:
        return f"""# {self.project.name}

{self.project.description}

Gerado pelo **PDGS** — Plataforma de Design System Gerador Seguro.

## Design System: {self.ds.name} v{self.ds.version}

### Paleta de cores
```json
{json.dumps(self.ds.color_palette, indent=2, ensure_ascii=False)}
```

### Componentes
**Atoms**
{self._list_components('atom')}

**Molecules**
{self._list_components('molecule')}

**Organisms**
{self._list_components('organism')}

## Como usar
```bash
npm install
npm run dev
```

Gerado em {self.project.created_at:%Y-%m-%d}.
"""

    def _record(self, path: str) -> None:
        from projects.models import ProjectExport

        ProjectExport.objects.create(
            project=self.project, tech_stack=self.project.tech_stack,
            export_path=path, succeeded=True,
        )
        self.project.export_path = path
        self.project.status = "exported"
        self.project.save(update_fields=["export_path", "status"])
