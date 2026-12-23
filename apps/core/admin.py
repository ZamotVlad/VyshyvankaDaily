from django.contrib import admin
from unfold.admin import ModelAdmin

from .models import DownloadCounter


@admin.register(DownloadCounter)
class DownloadCounterAdmin(ModelAdmin):
    list_display = ("name", "type_label", "month_label", "total")
    list_filter = ("month",)
    search_fields = ("file",)
    readonly_fields = ("file", "month", "total")

    @admin.display(description="Файл", ordering="file")
    def name(self, obj):
        return obj.file.rsplit("/", 1)[-1]

    @admin.display(description="Тип")
    def type_label(self, obj):
        return obj.kind

    @admin.display(description="Місяць", ordering="month")
    def month_label(self, obj):
        return obj.month.strftime("%m.%Y")

    def has_add_permission(self, request):
        return False
