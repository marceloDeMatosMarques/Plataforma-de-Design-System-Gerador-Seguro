from django import forms
from django.contrib import admin, messages
from django.shortcuts import redirect
from django.urls import path, reverse
from django.utils.html import format_html

from .models import AISettings


def _mask(key: str) -> str:
    """Prévia segura de uma chave: mostra início e fim, esconde o miolo."""
    if not key:
        return "—"
    if len(key) <= 8:
        return "•" * len(key) + f"  ({len(key)} caracteres)"
    return f"{key[:4]}…{key[-4:]}  ({len(key)} caracteres)"


class AISettingsForm(forms.ModelForm):
    """Mascara as chaves de API (mostra como pontinhos, mas mantém o valor salvo)."""

    class Meta:
        model = AISettings
        fields = "__all__"
        widgets = {
            "gemini_api_key": forms.PasswordInput(render_value=True),
            "claude_api_key": forms.PasswordInput(render_value=True),
            "openai_api_key": forms.PasswordInput(render_value=True),
        }


@admin.register(AISettings)
class AISettingsAdmin(admin.ModelAdmin):
    form = AISettingsForm
    readonly_fields = ["status_geral", "updated_at"]

    fieldsets = (
        ("Situação atual", {"fields": ("status_geral",)}),
        (
            "Modo de operação",
            {
                "description": (
                    "Controla se o sistema usa IA de verdade ou respostas simuladas. "
                    "Comece com o modo de teste LIGADO."
                ),
                "fields": ("use_mock",),
            },
        ),
        (
            "Google Gemini  ·  prioritário e gratuito",
            {
                "description": (
                    "Provedor principal. Basta esta chave para o sistema funcionar "
                    "sem custo. As chaves aparecem mascaradas (••••) — isso é normal, "
                    "o valor real fica salvo. Veja a prévia em 'Situação atual' acima."
                ),
                "fields": ("gemini_api_key", "gemini_model"),
            },
        ),
        (
            "Anthropic Claude  ·  opcional (pago)",
            {
                "description": (
                    "Melhora a qualidade em tarefas críticas (gerar/validar "
                    "componentes). Se vazio, essas tarefas usam o Gemini."
                ),
                "classes": ("collapse",),
                "fields": ("claude_api_key", "claude_model"),
            },
        ),
        (
            "OpenAI  ·  opcional (pago)",
            {
                "description": "Alternativa ao Claude. Só é usada se o Claude não estiver configurado.",
                "classes": ("collapse",),
                "fields": ("openai_api_key", "openai_model"),
            },
        ),
        ("Metadados", {"classes": ("collapse",), "fields": ("updated_at",)}),
    )

    # --- Painel de situação (readonly) -------------------------------------- #
    @admin.display(description="Situação atual")
    def status_geral(self, obj: AISettings):
        # Qual provedor seria usado para gerar componentes agora?
        if obj.use_mock:
            ativo = "MOCK (nenhuma chamada real)"
        elif obj.claude_api_key:
            ativo = "Claude"
        elif obj.openai_api_key:
            ativo = "OpenAI"
        elif obj.gemini_api_key:
            ativo = "Gemini"
        else:
            ativo = "NENHUM (configure uma chave)"

        mock_banner = (
            '<div style="background:#fef9c3;color:#854d0e;padding:10px 14px;border-radius:8px;'
            'margin-bottom:10px;font-weight:600">⚠ MODO TESTE LIGADO — nenhuma chamada real de IA '
            'é feita. Desligue "Modo de teste" abaixo para usar as chaves.</div>'
            if obj.use_mock else
            '<div style="background:#dcfce7;color:#166534;padding:10px 14px;border-radius:8px;'
            'margin-bottom:10px;font-weight:600">✓ IA REAL LIGADA.</div>'
        )

        linhas = ""
        for nome, key, model in (
            ("Gemini", obj.gemini_api_key, obj.gemini_model),
            ("Claude", obj.claude_api_key, obj.claude_model),
            ("OpenAI", obj.openai_api_key, obj.openai_model),
        ):
            cor = "#166534" if key else "#991b1b"
            marca = "✓ configurada" if key else "✗ vazia"
            linhas += (
                f'<tr><td style="padding:4px 12px"><b>{nome}</b></td>'
                f'<td style="padding:4px 12px;color:{cor}">{marca}</td>'
                f'<td style="padding:4px 12px;font-family:monospace">{_mask(key)}</td>'
                f'<td style="padding:4px 12px;color:#555">{model}</td></tr>'
            )

        reload_url = reverse("admin:core_aisettings_reload_env")
        return format_html(
            "{}"
            '<p style="margin:6px 0"><b>Provedor ativo para gerar componentes:</b> {}</p>'
            '<table style="border-collapse:collapse;margin:6px 0">'
            '<tr style="border-bottom:1px solid #ddd"><th style="text-align:left;padding:4px 12px">Provedor</th>'
            '<th style="text-align:left;padding:4px 12px">Chave</th>'
            '<th style="text-align:left;padding:4px 12px">Prévia</th>'
            '<th style="text-align:left;padding:4px 12px">Modelo</th></tr>{}</table>'
            '<p style="margin-top:10px"><a class="button" href="{}">↻ Recarregar chaves do .env</a> '
            '<span style="color:#777;font-size:12px">(use se atualizou o .env depois; reinicie o servidor antes)</span></p>',
            format_html(mock_banner), ativo, format_html(linhas), reload_url,
        )

    # --- URL para recarregar do .env ---------------------------------------- #
    def get_urls(self):
        urls = super().get_urls()
        custom = [
            path("reload-env/", self.admin_site.admin_view(self.reload_env_view),
                 name="core_aisettings_reload_env"),
        ]
        return custom + urls

    def reload_env_view(self, request):
        obj = AISettings.reload_from_env()
        messages.success(
            request,
            "Chaves recarregadas do .env (valores lidos na inicialização do servidor).",
        )
        return redirect(reverse("admin:core_aisettings_change", args=[obj.pk]))

    # --- Singleton: sempre 1 registro, sem apagar --------------------------- #
    def has_add_permission(self, request):
        return not AISettings.objects.exists()

    def has_delete_permission(self, request, obj=None):
        return False

    def changelist_view(self, request, extra_context=None):
        obj = AISettings.load()
        return redirect(reverse("admin:core_aisettings_change", args=[obj.pk]))
