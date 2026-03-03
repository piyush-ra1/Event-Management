from __future__ import annotations

from django.contrib.auth.models import AbstractUser
from django.db import models


class User(AbstractUser):
    class Role(models.TextChoices):
        ADMIN = "ADMIN", "Admin"
        ORGANIZER = "ORGANIZER", "Organizer"
        PARTICIPANT = "PARTICIPANT", "Participant"

    role = models.CharField(max_length=20, choices=Role.choices, default=Role.PARTICIPANT, db_index=True)

    def save(self, *args, **kwargs):
        if self.is_superuser and self.role != self.Role.ADMIN:
            self.role = self.Role.ADMIN
        if self.role == self.Role.ADMIN:
            self.is_staff = True
        return super().save(*args, **kwargs)

    def is_admin_role(self) -> bool:
        return self.role == self.Role.ADMIN

    def is_organizer_role(self) -> bool:
        return self.role == self.Role.ORGANIZER

    def is_participant_role(self) -> bool:
        return self.role == self.Role.PARTICIPANT
