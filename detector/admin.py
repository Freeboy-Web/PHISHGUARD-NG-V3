from django.contrib import admin
from .models import ScanHistory


@admin.register(ScanHistory)
class ScanHistoryAdmin(admin.ModelAdmin):

    list_display = (
        "scan_type",
        "prediction",
        "confidence",
        "created_at",
    )

    search_fields = (
        "input_data",
        "prediction",
    )

    list_filter = (
        "scan_type",
        "prediction",
    )

    ordering = ("-created_at",)