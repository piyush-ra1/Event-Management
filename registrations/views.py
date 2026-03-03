from __future__ import annotations

from django.contrib import messages
from django.core.exceptions import PermissionDenied
from django.db import IntegrityError, transaction
from django.http import HttpRequest, HttpResponse
from django.shortcuts import get_object_or_404, redirect
from django.views.decorators.http import require_POST
from django.utils import timezone

from accounts.utils import is_admin, is_organizer, is_participant, role_required
from events.models import Event

from .forms import AttendanceUpdateForm, PaymentUpdateForm
from .models import Registration


@role_required("PARTICIPANT")
@require_POST
def register_for_event(request: HttpRequest, event_id: int) -> HttpResponse:
    if not is_participant(request.user) and not is_admin(request.user):
        raise PermissionDenied

    with transaction.atomic():
        event = get_object_or_404(
            Event.objects.select_for_update(),
            pk=event_id,
            is_active=True,
            start_datetime__gte=timezone.now(),
        )
        taken = Registration.objects.filter(event=event, is_cancelled=False).count()
        if taken >= event.max_capacity:
            messages.error(request, "Sorry, this event is fully booked.")
            return redirect("dashboard")

        existing = Registration.objects.filter(event=event, participant=request.user).first()
        if existing:
            if existing.is_cancelled:
                existing.is_cancelled = False
                existing.attendance_status = Registration.AttendanceStatus.REGISTERED
                existing.payment_status = (
                    Registration.PaymentStatus.PENDING
                    if event.event_type == Event.EventType.PAID
                    else Registration.PaymentStatus.PAID
                )
                existing.save()
                messages.success(request, "Registration restored.")
            else:
                messages.info(request, "You are already registered for this event.")
            return redirect("dashboard")

        try:
            Registration.objects.create(
                event=event,
                participant=request.user,
                payment_status=(
                    Registration.PaymentStatus.PENDING
                    if event.event_type == Event.EventType.PAID
                    else Registration.PaymentStatus.PAID
                ),
            )
        except IntegrityError:
            messages.info(request, "You are already registered for this event.")
            return redirect("dashboard")

    messages.success(request, "Registered successfully.")
    return redirect("dashboard")


@role_required("PARTICIPANT")
@require_POST
def cancel_registration(request: HttpRequest, registration_id: int) -> HttpResponse:
    reg = get_object_or_404(Registration, pk=registration_id, participant=request.user)
    if reg.is_cancelled:
        messages.info(request, "Registration is already cancelled.")
        return redirect("dashboard")
    reg.is_cancelled = True
    reg.save()
    messages.success(request, "Registration cancelled.")
    return redirect("dashboard")


@role_required("ORGANIZER")
@require_POST
def update_attendance(request: HttpRequest, registration_id: int) -> HttpResponse:
    reg = get_object_or_404(Registration.objects.select_related("event"), pk=registration_id)
    if not is_admin(request.user) and (not is_organizer(request.user) or reg.event.organizer_id != request.user.id):
        raise PermissionDenied
    if reg.is_cancelled:
        messages.error(request, "Cannot update a cancelled registration.")
        return redirect("event_participants", event_id=reg.event_id)

    form = AttendanceUpdateForm(request.POST, instance=reg)
    if form.is_valid():
        form.save()
        messages.success(request, "Attendance updated.")
    else:
        messages.error(request, "Invalid attendance update.")
    return redirect("event_participants", event_id=reg.event_id)


@role_required("ORGANIZER")
@require_POST
def update_payment(request: HttpRequest, registration_id: int) -> HttpResponse:
    reg = get_object_or_404(Registration.objects.select_related("event"), pk=registration_id)
    if not is_admin(request.user) and (not is_organizer(request.user) or reg.event.organizer_id != request.user.id):
        raise PermissionDenied
    if reg.is_cancelled:
        messages.error(request, "Cannot update a cancelled registration.")
        return redirect("event_participants", event_id=reg.event_id)

    form = PaymentUpdateForm(request.POST, instance=reg)
    if form.is_valid():
        form.save()
        messages.success(request, "Payment updated.")
    else:
        messages.error(request, "Invalid payment update.")
    return redirect("event_participants", event_id=reg.event_id)
