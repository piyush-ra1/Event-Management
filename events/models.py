from __future__ import annotations

from decimal import Decimal

from django.conf import settings
from django.core.exceptions import ValidationError
from django.core.validators import MinValueValidator
from django.db import models
from django.utils import timezone


class Event(models.Model):
    class EventType(models.TextChoices):
        FREE = "FREE", "Free"
        PAID = "PAID", "Paid"

    title = models.CharField(max_length=255, db_index=True)
    description = models.TextField()
    location = models.CharField(max_length=255, db_index=True)
    start_datetime = models.DateTimeField(db_index=True)
    end_datetime = models.DateTimeField()
    event_type = models.CharField(max_length=10, choices=EventType.choices, default=EventType.FREE, db_index=True)
    ticket_price = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        null=True,
        blank=True,
        validators=[MinValueValidator(Decimal("0.00"))],
    )
    max_capacity = models.PositiveIntegerField(validators=[MinValueValidator(1)])
    organizer = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="organized_events", db_index=True)
    created_at = models.DateTimeField(default=timezone.now)
    is_active = models.BooleanField(default=True, db_index=True)

    class Meta:
        ordering = ["-start_datetime"]
        indexes = [
            models.Index(fields=["title"], name="event_title_idx"),
            models.Index(fields=["location"], name="event_location_idx"),
            models.Index(fields=["start_datetime"], name="event_start_dt_idx"),
            models.Index(fields=["organizer"], name="event_organizer_idx"),
        ]

    def __str__(self) -> str:
        return self.title

    @property
    def available_seats(self) -> int:
        taken = self.registrations.filter(is_cancelled=False).count()
        remaining = int(self.max_capacity) - int(taken)
        return max(0, remaining)

    def clean(self) -> None:
        if self.end_datetime and self.start_datetime and self.end_datetime < self.start_datetime:
            raise ValidationError({"end_datetime": "End date/time cannot be earlier than start date/time."})

        if self.event_type == self.EventType.PAID:
            if self.ticket_price is None:
                raise ValidationError({"ticket_price": "Ticket price is required for paid events."})
            if self.ticket_price < 0:
                raise ValidationError({"ticket_price": "Ticket price cannot be negative."})
        else:
            if self.ticket_price not in (None, Decimal("0.00")):
                raise ValidationError({"ticket_price": "Ticket price must be empty for free events."})

    def save(self, *args, **kwargs):
        self.full_clean()
        return super().save(*args, **kwargs)

    def paid_registrations_count(self) -> int:
        return self.registrations.filter(is_cancelled=False, payment_status="PAID").count()

    def total_revenue(self) -> Decimal:
        if self.event_type != self.EventType.PAID or self.ticket_price is None:
            return Decimal("0.00")
        return self.ticket_price * Decimal(self.paid_registrations_count())

