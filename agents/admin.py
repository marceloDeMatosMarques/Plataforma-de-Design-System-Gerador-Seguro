from django.contrib import admin

from .models import Agent, AgentTask


@admin.register(Agent)
class AgentAdmin(admin.ModelAdmin):
    list_display = ["name", "specialty", "provider", "is_active", "total_requests"]
    list_filter = ["specialty", "provider", "is_active"]
    search_fields = ["name"]


@admin.register(AgentTask)
class AgentTaskAdmin(admin.ModelAdmin):
    list_display = ["task_type", "agent", "status", "provider_used", "created_at"]
    list_filter = ["status", "provider_used", "task_type"]
    readonly_fields = ["created_at", "started_at", "completed_at"]
