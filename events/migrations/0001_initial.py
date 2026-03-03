from decimal import Decimal

from django.conf import settings
from django.db import migrations, models
import django.core.validators
import django.db.models.deletion
import django.utils.timezone


class Migration(migrations.Migration):
    initial = True

    dependencies = [
        migrations.swappable_dependency(settings.AUTH_USER_MODEL),
    ]

    operations = [
        migrations.CreateModel(
            name="Event",
            fields=[
                ("id", models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name="ID")),
                ("title", models.CharField(db_index=True, max_length=255)),
                ("description", models.TextField()),
                ("location", models.CharField(db_index=True, max_length=255)),
                ("start_datetime", models.DateTimeField(db_index=True)),
                ("end_datetime", models.DateTimeField()),
                ("event_type", models.CharField(choices=[("FREE", "Free"), ("PAID", "Paid")], db_index=True, default="FREE", max_length=10)),
                ("ticket_price", models.DecimalField(blank=True, decimal_places=2, max_digits=10, null=True, validators=[django.core.validators.MinValueValidator(Decimal("0.00"))])),
                ("max_capacity", models.PositiveIntegerField(validators=[django.core.validators.MinValueValidator(1)])),
                ("created_at", models.DateTimeField(default=django.utils.timezone.now)),
                ("is_active", models.BooleanField(db_index=True, default=True)),
                ("organizer", models.ForeignKey(db_index=True, on_delete=django.db.models.deletion.CASCADE, related_name="organized_events", to=settings.AUTH_USER_MODEL)),
            ],
            options={
                "ordering": ["-start_datetime"],
            },
        ),
        migrations.AddIndex(
            model_name="event",
            index=models.Index(fields=["title"], name="event_title_idx"),
        ),
        migrations.AddIndex(
            model_name="event",
            index=models.Index(fields=["location"], name="event_location_idx"),
        ),
        migrations.AddIndex(
            model_name="event",
            index=models.Index(fields=["start_datetime"], name="event_start_dt_idx"),
        ),
        migrations.AddIndex(
            model_name="event",
            index=models.Index(fields=["organizer"], name="event_organizer_idx"),
        ),
    ]

