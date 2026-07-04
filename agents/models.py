"""Modelos do sistema de agentes IA."""
from django.db import models


class Agent(models.Model):
    """Agente IA especializado em uma área específica."""

    SPECIALTIES = [
        ("design", "Design System Specialist"),
        ("component", "Component Builder"),
        ("layout", "Layout Architect"),
        ("accessibility", "Accessibility Expert"),
        ("performance", "Performance Optimizer"),
    ]

    # Provedor de IA. "auto" deixa o AIProvider escolher com base no task_type
    # (tarefas críticas → Claude se configurado; caso contrário Gemini).
    PROVIDERS = [
        ("auto", "Automático (com fallback)"),
        ("gemini", "Google Gemini"),
        ("claude", "Anthropic Claude"),
        ("openai", "OpenAI"),
    ]

    name = models.CharField(max_length=100)
    specialty = models.CharField(max_length=50, choices=SPECIALTIES)
    system_prompt = models.TextField(help_text="Prompt base do agente")

    provider = models.CharField(max_length=20, choices=PROVIDERS, default="auto")
    # Vazio = usa o modelo padrão do provedor definido em settings.AI_SETTINGS.
    model = models.CharField(
        max_length=80, blank=True, help_text="ID do modelo (vazio = padrão do provedor)"
    )
    temperature = models.FloatField(default=0.7)
    max_tokens = models.IntegerField(default=4000)

    # Estatísticas
    total_requests = models.IntegerField(default=0)
    success_rate = models.FloatField(default=0.0)

    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["specialty", "name"]

    def __str__(self) -> str:
        return f"{self.name} ({self.get_specialty_display()})"


class AgentTask(models.Model):
    """Tarefa executada por um agente (histórico e status)."""

    STATUS = [
        ("pending", "Pendente"),
        ("processing", "Processando"),
        ("completed", "Concluída"),
        ("failed", "Falhou"),
    ]

    agent = models.ForeignKey(Agent, on_delete=models.CASCADE, related_name="tasks")
    project = models.ForeignKey(
        "projects.Project", on_delete=models.CASCADE, related_name="agent_tasks",
        null=True, blank=True,
    )

    task_type = models.CharField(max_length=100)
    input_data = models.JSONField(default=dict, blank=True)
    output_data = models.JSONField(null=True, blank=True)

    status = models.CharField(max_length=20, choices=STATUS, default="pending")
    error_message = models.TextField(blank=True)

    # Rastreabilidade da chamada de IA
    provider_used = models.CharField(max_length=20, blank=True)
    model_used = models.CharField(max_length=80, blank=True)

    started_at = models.DateTimeField(null=True, blank=True)
    completed_at = models.DateTimeField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created_at"]

    def __str__(self) -> str:
        return f"{self.task_type} [{self.get_status_display()}]"
