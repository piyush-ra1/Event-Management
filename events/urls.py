from django.urls import path

from . import views


urlpatterns = [
    path("create/", views.event_create, name="event_create"),
    path("<int:event_id>/", views.event_detail, name="event_detail"),
    path("<int:event_id>/edit/", views.event_update, name="event_update"),
    path("<int:event_id>/delete/", views.event_delete, name="event_delete"),
    path("<int:event_id>/participants/", views.event_participants, name="event_participants"),
]

