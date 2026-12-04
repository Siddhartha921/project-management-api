from django.contrib import admin
from .models import Task

@admin.register(Task)
class TaskAdmin(admin.ModelAdmin):

    list_display = (
        "title",
        "project",
        "assigned_to",
        "created_by",
        "status",
        "priority",
        "due_date",
    )

    list_filter = (
        "status",
        "priority",
        "created_at",
    )

    search_fields = (
        "title",
        "description",
        "project__name",
        "assigned_to__username",
    )

    readonly_fields = (
        "created_at",
        "updated_at",
    )