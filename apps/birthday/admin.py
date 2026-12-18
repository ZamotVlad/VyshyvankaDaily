from django.contrib import admin
from unfold.admin import ModelAdmin

from .models import PollCounter


@admin.register(PollCounter)
class PollCounterAdmin(ModelAdmin):
    list_display = ("key", "yes", "no", "updated_at")
    readonly_fields = ("key", "yes", "no", "updated_at")

    def has_add_permission(self, request):
        return False
