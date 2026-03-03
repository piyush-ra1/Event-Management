from __future__ import annotations

from django import forms

from .models import Registration


class AttendanceUpdateForm(forms.ModelForm):
    class Meta:
        model = Registration
        fields = ["attendance_status"]


class PaymentUpdateForm(forms.ModelForm):
    class Meta:
        model = Registration
        fields = ["payment_status"]

