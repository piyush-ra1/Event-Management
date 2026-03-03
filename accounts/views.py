from __future__ import annotations

from decimal import Decimal

from django.contrib import messages
from django.contrib.auth import login
from django.contrib.auth.decorators import login_required
from django.db.models import Count, Q
from django.http import HttpRequest, HttpResponse
from django.shortcuts import redirect, render
from django.utils import timezone

from events.forms import EventSearchForm
from events.models import Event
from registrations.models import Registration

from .forms import SignUpForm
from .models import User
from .utils import is_admin, is_organizer, is_participant


def register(request: HttpRequest) -> HttpResponse:
    if request.user.is_authenticated:
        return redirect("dashboard")

    if request.method == "POST":
        form = SignUpForm(request.POST)
        if form.is_valid():
            user: User = form.save(commit=False)
            user.role = form.cleaned_data["role"]
            user.save()
            login(request, user)
            messages.success(request, "Account created successfully.")
            return redirect("dashboard")
    else:
        form = SignUpForm()

    return render(request, "accounts/register.html", {"form": form})


@login_required
def dashboard(request: HttpRequest) -> HttpResponse:
    if is_admin(request.user):
        events = Event.objects.all().annotate(
            participant_count=Count("registrations", filter=Q(registrations__is_cancelled=False))
        )
        total_registrations = Registration.objects.filter(is_cancelled=False).count()
        total_revenue = Decimal("0.00")
        for event in events:
            total_revenue += event.total_revenue()
        return render(
            request,
            "accounts/dashboard_admin.html",
            {
                "events": events,
                "total_registrations": total_registrations,
                "total_revenue": total_revenue,
            },
        )

    if is_organizer(request.user):
        events = (
            Event.objects.filter(organizer=request.user)
            .annotate(participant_count=Count("registrations", filter=Q(registrations__is_cancelled=False)))
            .order_by("-start_datetime")
        )
        return render(request, "accounts/dashboard_organizer.html", {"events": events})

    if is_participant(request.user):
        events_qs = Event.objects.filter(is_active=True, start_datetime__gte=timezone.now()).order_by("start_datetime")
        form = EventSearchForm(request.GET or None)
        if form.is_valid():
            q = form.cleaned_data.get("q")
            if q:
                events_qs = events_qs.filter(title__icontains=q)
            location = form.cleaned_data.get("location")
            if location:
                events_qs = events_qs.filter(location__icontains=location)
            event_type = form.cleaned_data.get("event_type")
            if event_type:
                events_qs = events_qs.filter(event_type=event_type)
            date_from = form.cleaned_data.get("date_from")
            if date_from:
                events_qs = events_qs.filter(start_datetime__date__gte=date_from)
            date_to = form.cleaned_data.get("date_to")
            if date_to:
                events_qs = events_qs.filter(start_datetime__date__lte=date_to)

        my_regs = (
            Registration.objects.filter(participant=request.user, is_cancelled=False)
            .select_related("event")
            .order_by("-registered_at")
        )
        my_event_ids = {r.event_id for r in my_regs}
        return render(
            request,
            "accounts/dashboard_participant.html",
            {"events": events_qs, "form": form, "my_regs": my_regs, "my_event_ids": my_event_ids},
        )

    messages.error(request, "Your account does not have a valid role assigned. Contact the administrator.")
    return redirect("logout")
