"""Modelos do app core — configuração global editável pelo admin."""
from django.conf import settings
from django.db import models


class AISettings(models.Model):
    """Configuração de IA editável pelo admin (linha única / singleton).

    Substitui a necessidade de editar o arquivo .env na mão: as chaves e modelos
    definidos aqui têm prioridade sobre o .env. Se nenhum valor for preenchido
    aqui, o sistema cai de volta para o que estiver no .env.
    """

    # --- Modo ---------------------------------------------------------------
    use_mock = models.BooleanField(
        default=True,
        verbose_name="Modo de teste (mock)",
        help_text=(
            "LIGADO: o sistema NÃO chama nenhuma API de IA — gera respostas "
            "simuladas. Use durante o desenvolvimento para não gastar créditos. "
            "DESLIGUE apenas quando quiser usar a IA de verdade (exige uma chave "
            "abaixo)."
        ),
    )

    # --- Google Gemini (prioritário, gratuito) ------------------------------
    gemini_api_key = models.CharField(
        max_length=200, blank=True,
        verbose_name="Gemini · Chave de API",
        help_text=(
            "Provedor PRIORITÁRIO e GRATUITO (≈60 req/min, 1500 req/dia). "
            "Pegue em https://aistudio.google.com/app/apikey. Usado para análise "
            "de templates, conversão e como plano B dos demais."
        ),
    )
    gemini_model = models.CharField(
        max_length=80, default="gemini-1.5-pro",
        verbose_name="Gemini · Modelo",
        help_text="ID do modelo Gemini. Padrão: gemini-1.5-pro.",
    )

    # --- Anthropic Claude (opcional, pago) ----------------------------------
    claude_api_key = models.CharField(
        max_length=200, blank=True,
        verbose_name="Claude · Chave de API",
        help_text=(
            "OPCIONAL e PAGO. Se preenchida, é usada em tarefas críticas "
            "(gerar e validar componentes). Sem ela, essas tarefas caem no "
            "Gemini. Pegue em https://console.anthropic.com/."
        ),
    )
    claude_model = models.CharField(
        max_length=80, default="claude-sonnet-4-6",
        verbose_name="Claude · Modelo",
        help_text="ID do modelo Claude. Padrão: claude-sonnet-4-6.",
    )

    # --- OpenAI (opcional, pago) --------------------------------------------
    openai_api_key = models.CharField(
        max_length=200, blank=True,
        verbose_name="OpenAI · Chave de API",
        help_text=(
            "OPCIONAL e PAGO. Alternativa ao Claude. Só é usada se o Claude não "
            "estiver configurado. Pegue em https://platform.openai.com/api-keys."
        ),
    )
    openai_model = models.CharField(
        max_length=80, default="gpt-4o",
        verbose_name="OpenAI · Modelo",
        help_text="ID do modelo OpenAI. Padrão: gpt-4o.",
    )

    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = "Configuração de IA"
        verbose_name_plural = "Configuração de IA"

    def __str__(self) -> str:
        return "Configuração de IA"

    # --- Singleton ----------------------------------------------------------
    def save(self, *args, **kwargs):
        self.pk = 1  # força linha única
        super().save(*args, **kwargs)

    @classmethod
    def _env_defaults(cls) -> dict:
        """Valores iniciais vindos do .env (settings.AI_SETTINGS)."""
        ai = getattr(settings, "AI_SETTINGS", {})
        return {
            "use_mock": ai.get("USE_MOCK", True),
            "gemini_api_key": ai.get("GEMINI", {}).get("api_key", ""),
            "gemini_model": ai.get("GEMINI", {}).get("model", "gemini-1.5-pro"),
            "claude_api_key": ai.get("CLAUDE", {}).get("api_key", ""),
            "claude_model": ai.get("CLAUDE", {}).get("model", "claude-sonnet-4-6"),
            "openai_api_key": ai.get("OPENAI", {}).get("api_key", ""),
            "openai_model": ai.get("OPENAI", {}).get("model", "gpt-4o"),
        }

    @classmethod
    def load(cls) -> "AISettings":
        """Retorna a linha única, criando-a com os valores do .env na 1ª vez."""
        obj, _ = cls.objects.get_or_create(pk=1, defaults=cls._env_defaults())
        return obj

    @classmethod
    def reload_from_env(cls) -> "AISettings":
        """Reescreve a linha única com os valores atuais do .env.

        Útil quando você atualizou o .env DEPOIS que a linha já existia (o .env
        normalmente só é lido na primeira criação). Obs.: os valores do .env são
        lidos na inicialização do servidor — se editou o .env com o servidor
        rodando, reinicie-o antes de recarregar.
        """
        obj = cls.load()
        for field, value in cls._env_defaults().items():
            setattr(obj, field, value)
        obj.save()
        return obj

    def as_config(self) -> dict:
        """Formata para o AIProvider (mesmo shape de settings.AI_SETTINGS)."""
        return {
            "USE_MOCK": self.use_mock,
            "GEMINI": {"api_key": self.gemini_api_key.strip(), "model": self.gemini_model.strip()},
            "CLAUDE": {"api_key": self.claude_api_key.strip(), "model": self.claude_model.strip()},
            "OPENAI": {"api_key": self.openai_api_key.strip(), "model": self.openai_model.strip()},
        }
