from django.contrib import admin

from .models import Registration


@admin.register(Registration)
class RegistrationAdmin(admin.ModelAdmin):
    list_display = ("event", "participant", "registered_at", "payment_status", "attendance_status", "is_cancelled")
    list_filter = ("payment_status", "attendance_status", "is_cancelled")
    search_fields = ("event__title", "participant__username", "participant__email")

