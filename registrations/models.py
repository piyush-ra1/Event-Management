from __future__ import annotations

from django.conf import settings
from django.core.exceptions import ValidationError
from django.db import models
from django.utils import timezone


class Registration(models.Model):
    class PaymentStatus(models.TextChoices):
        PENDING = "PENDING", "Pending"
        PAID = "PAID", "Paid"

    class AttendanceStatus(models.TextChoices):
        REGISTERED = "REGISTERED", "Registered"
        ATTENDED = "ATTENDED", "Attended"

    event = models.ForeignKey("events.Event", on_delete=models.CASCADE, related_name="registrations", db_index=True)
    participant = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="registrations", db_index=True)
    registered_at = models.DateTimeField(default=timezone.now, db_index=True)
    payment_status = models.CharField(max_length=10, choices=PaymentStatus.choices, default=PaymentStatus.PENDING, db_index=True)
    attendance_status = models.CharField(
        max_length=15, choices=AttendanceStatus.choices, default=AttendanceStatus.REGISTERED, db_index=True
    )
    is_cancelled = models.BooleanField(default=False, db_index=True)

    class Meta:
        constraints = [
            models.UniqueConstraint(fields=["event", "participant"], name="uniq_event_participant"),
        ]
        indexes = [
            models.Index(fields=["participant"], name="reg_participant_idx"),
            models.Index(fields=["event"], name="reg_event_idx"),
        ]
        ordering = ["-registered_at"]

    def __str__(self) -> str:
        return f"{self.participant_id} -> {self.event_id}"

    def clean(self) -> None:
        if self.event_id is None or self.participant_id is None:
            return

        if not self.event.is_active:
            raise ValidationError("Cannot register for an inactive event.")

        if not self.is_cancelled:
            is_new = self.pk is None
            is_reactivating = False
            if not is_new:
                previous = Registration.objects.filter(pk=self.pk).values("is_cancelled").first()
                is_reactivating = bool(previous and previous["is_cancelled"])

            if (is_new or is_reactivating) and self.event.available_seats <= 0:
                raise ValidationError("Event capacity is full.")

    def save(self, *args, **kwargs):
        self.full_clean()
        return super().save(*args, **kwargs)
