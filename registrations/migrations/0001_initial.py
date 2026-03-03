from django.conf import settings
from django.db import migrations, models
import django.db.models.deletion
import django.utils.timezone


class Migration(migrations.Migration):
    initial = True

    dependencies = [
        ("events", "0001_initial"),
        migrations.swappable_dependency(settings.AUTH_USER_MODEL),
    ]

    operations = [
        migrations.CreateModel(
            name="Registration",
            fields=[
                ("id", models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name="ID")),
                ("registered_at", models.DateTimeField(db_index=True, default=django.utils.timezone.now)),
                ("payment_status", models.CharField(choices=[("PENDING", "Pending"), ("PAID", "Paid")], db_index=True, default="PENDING", max_length=10)),
                ("attendance_status", models.CharField(choices=[("REGISTERED", "Registered"), ("ATTENDED", "Attended")], db_index=True, default="REGISTERED", max_length=15)),
                ("is_cancelled", models.BooleanField(db_index=True, default=False)),
                ("event", models.ForeignKey(db_index=True, on_delete=django.db.models.deletion.CASCADE, related_name="registrations", to="events.event")),
                ("participant", models.ForeignKey(db_index=True, on_delete=django.db.models.deletion.CASCADE, related_name="registrations", to=settings.AUTH_USER_MODEL)),
            ],
            options={
                "ordering": ["-registered_at"],
            },
        ),
        migrations.AddIndex(
            model_name="registration",
            index=models.Index(fields=["participant"], name="reg_participant_idx"),
        ),
        migrations.AddIndex(
            model_name="registration",
            index=models.Index(fields=["event"], name="reg_event_idx"),
        ),
        migrations.AddConstraint(
            model_name="registration",
            constraint=models.UniqueConstraint(fields=("event", "participant"), name="uniq_event_participant"),
        ),
    ]

