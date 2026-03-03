from __future__ import annotations

from django.contrib import messages
from django.core.exceptions import PermissionDenied
from django.db.models import Count, Q
from django.http import HttpRequest, HttpResponse
from django.shortcuts import get_object_or_404, redirect, render

from accounts.utils import is_admin, is_organizer, role_required
from registrations.models import Registration

from .forms import EventForm, OrganizerEventForm
from .models import Event


@role_required("ORGANIZER")
def event_create(request: HttpRequest) -> HttpResponse:
    if is_admin(request.user):
        form_class = EventForm
    elif is_organizer(request.user):
        form_class = OrganizerEventForm
    else:
        raise PermissionDenied

    if request.method == "POST":
        form = form_class(request.POST)
        if form.is_valid():
            event: Event = form.save(commit=False)
            if is_organizer(request.user) and not is_admin(request.user):
                event.organizer = request.user
            event.save()
            messages.success(request, "Event created successfully.")
            return redirect("dashboard")
    else:
        form = form_class()

    return render(request, "events/event_form.html", {"form": form, "mode": "create"})


@role_required("ORGANIZER")
def event_update(request: HttpRequest, event_id: int) -> HttpResponse:
    event = get_object_or_404(Event, pk=event_id)
    if not is_admin(request.user) and event.organizer_id != request.user.id:
        raise PermissionDenied

    form_class = EventForm if is_admin(request.user) else OrganizerEventForm
    if request.method == "POST":
        form = form_class(request.POST, instance=event)
        if form.is_valid():
            updated: Event = form.save(commit=False)
            if not is_admin(request.user):
                updated.organizer = request.user
            updated.save()
            messages.success(request, "Event updated successfully.")
            return redirect("dashboard")
    else:
        form = form_class(instance=event)

    return render(request, "events/event_form.html", {"form": form, "mode": "edit", "event": event})


@role_required("ORGANIZER")
def event_delete(request: HttpRequest, event_id: int) -> HttpResponse:
    event = get_object_or_404(Event, pk=event_id)
    if not is_admin(request.user) and event.organizer_id != request.user.id:
        raise PermissionDenied

    if request.method == "POST":
        event.delete()
        messages.success(request, "Event deleted.")
        return redirect("dashboard")

    return render(request, "events/event_confirm_delete.html", {"event": event})


@role_required("ORGANIZER")
def event_participants(request: HttpRequest, event_id: int) -> HttpResponse:
    event = get_object_or_404(
        Event.objects.annotate(participant_count=Count("registrations", filter=Q(registrations__is_cancelled=False))),
        pk=event_id,
    )
    if not is_admin(request.user) and event.organizer_id != request.user.id:
        raise PermissionDenied

    registrations = (
        Registration.objects.filter(event=event, is_cancelled=False)
        .select_related("participant")
        .order_by("participant__username")
    )
    return render(
        request,
        "events/event_participants.html",
        {"event": event, "registrations": registrations},
    )


@role_required("ORGANIZER")
def event_detail(request: HttpRequest, event_id: int) -> HttpResponse:
    event = get_object_or_404(Event, pk=event_id)
    if not is_admin(request.user) and event.organizer_id != request.user.id:
        raise PermissionDenied
    return render(request, "events/event_detail.html", {"event": event})

