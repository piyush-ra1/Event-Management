from django.urls import path

from . import views


urlpatterns = [
    path("event/<int:event_id>/register/", views.register_for_event, name="register_for_event"),
    path("<int:registration_id>/cancel/", views.cancel_registration, name="cancel_registration"),
    path("<int:registration_id>/attendance/", views.update_attendance, name="update_attendance"),
    path("<int:registration_id>/payment/", views.update_payment, name="update_payment"),
]

