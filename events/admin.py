from django.contrib import admin

from .models import Event


@admin.register(Event)
class EventAdmin(admin.ModelAdmin):
    list_display = ("title", "location", "start_datetime", "end_datetime", "event_type", "max_capacity", "is_active")
    list_filter = ("event_type", "is_active", "location")
    search_fields = ("title", "location")

