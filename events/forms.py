from __future__ import annotations

from decimal import Decimal

from django import forms

from .models import Event


class EventForm(forms.ModelForm):
    class Meta:
        model = Event
        fields = [
            "title",
            "description",
            "location",
            "start_datetime",
            "end_datetime",
            "event_type",
            "ticket_price",
            "max_capacity",
            "organizer",
            "is_active",
        ]
        widgets = {
            "start_datetime": forms.DateTimeInput(attrs={"type": "datetime-local"}),
            "end_datetime": forms.DateTimeInput(attrs={"type": "datetime-local"}),
        }

    def clean(self):
        cleaned = super().clean()
        event_type = cleaned.get("event_type")
        ticket_price = cleaned.get("ticket_price")

        if event_type == Event.EventType.PAID:
            if ticket_price in (None, ""):
                self.add_error("ticket_price", "Ticket price is required for paid events.")
        else:
            cleaned["ticket_price"] = None

        if ticket_price is not None and ticket_price != "" and ticket_price < Decimal("0.00"):
            self.add_error("ticket_price", "Ticket price cannot be negative.")

        start = cleaned.get("start_datetime")
        end = cleaned.get("end_datetime")
        if start and end and end < start:
            self.add_error("end_datetime", "End date/time cannot be earlier than start date/time.")

        return cleaned

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for name, field in self.fields.items():
            widget = field.widget
            if isinstance(widget, forms.CheckboxInput):
                widget.attrs.setdefault("class", "form-check-input")
            elif isinstance(widget, forms.Select):
                widget.attrs.setdefault("class", "form-select")
            else:
                widget.attrs.setdefault("class", "form-control")


class OrganizerEventForm(EventForm):
    class Meta(EventForm.Meta):
        fields = [
            "title",
            "description",
            "location",
            "start_datetime",
            "end_datetime",
            "event_type",
            "ticket_price",
            "max_capacity",
            "is_active",
        ]


class EventSearchForm(forms.Form):
    q = forms.CharField(required=False, label="Title")
    location = forms.CharField(required=False)
    event_type = forms.ChoiceField(required=False, choices=[("", "All")] + list(Event.EventType.choices))
    date_from = forms.DateField(required=False, widget=forms.DateInput(attrs={"type": "date"}))
    date_to = forms.DateField(required=False, widget=forms.DateInput(attrs={"type": "date"}))

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for name, field in self.fields.items():
            widget = field.widget
            if isinstance(widget, forms.Select):
                widget.attrs.setdefault("class", "form-select")
            else:
                widget.attrs.setdefault("class", "form-control")
