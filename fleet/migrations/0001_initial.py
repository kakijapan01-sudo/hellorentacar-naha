# Generated for the Hello Rentacar Naha fleet management app.
from django.db import migrations, models
import django.db.models.deletion


class Migration(migrations.Migration):
    initial = True

    dependencies = []

    operations = [
        migrations.CreateModel(
            name="Reservation",
            fields=[
                ("id", models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name="ID")),
                ("order_number", models.CharField(max_length=64, unique=True)),
                ("platform", models.CharField(max_length=80)),
                ("customer_name", models.CharField(max_length=120)),
                ("phone", models.CharField(blank=True, max_length=40)),
                ("flight_number", models.CharField(blank=True, max_length=40)),
                ("pickup_time", models.DateTimeField()),
                ("return_time", models.DateTimeField()),
                ("car_type", models.CharField(max_length=80)),
                ("price", models.DecimalField(decimal_places=2, default=0, max_digits=10)),
                ("insurance", models.CharField(choices=[("none", "None"), ("basic", "Basic"), ("full", "Full")], default="none", max_length=20)),
                ("note", models.TextField(blank=True)),
            ],
            options={"ordering": ["pickup_time", "order_number"]},
        ),
        migrations.CreateModel(
            name="Vehicle",
            fields=[
                ("id", models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name="ID")),
                ("plate_number", models.CharField(max_length=32, unique=True)),
                ("car_type", models.CharField(max_length=80)),
                ("color", models.CharField(blank=True, max_length=40)),
                ("status", models.CharField(choices=[("available", "Available"), ("reserved", "Reserved"), ("dispatched", "Dispatched"), ("repair", "Repair"), ("inactive", "Inactive")], default="available", max_length=20)),
                ("shaken_date", models.DateField(blank=True, null=True)),
                ("six_month_check_date", models.DateField(blank=True, null=True)),
                ("battery_status", models.CharField(choices=[("good", "Good"), ("check", "Needs check"), ("replace", "Needs replacement")], default="good", max_length=20)),
                ("tire_status", models.CharField(choices=[("good", "Good"), ("check", "Needs check"), ("replace", "Needs replacement")], default="good", max_length=20)),
                ("note", models.TextField(blank=True)),
            ],
            options={"ordering": ["plate_number"]},
        ),
        migrations.CreateModel(
            name="Repair",
            fields=[
                ("id", models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name="ID")),
                ("repair_shop", models.CharField(max_length=120)),
                ("problem", models.TextField()),
                ("start_date", models.DateField()),
                ("finish_date", models.DateField(blank=True, null=True)),
                ("cost", models.DecimalField(decimal_places=2, default=0, max_digits=10)),
                ("status", models.CharField(choices=[("planned", "Planned"), ("in_progress", "In progress"), ("finished", "Finished"), ("cancelled", "Cancelled")], default="planned", max_length=20)),
                ("note", models.TextField(blank=True)),
                ("vehicle", models.ForeignKey(on_delete=django.db.models.deletion.PROTECT, related_name="repairs", to="fleet.vehicle")),
            ],
            options={"ordering": ["-start_date", "vehicle__plate_number"]},
        ),
        migrations.CreateModel(
            name="Dispatch",
            fields=[
                ("id", models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name="ID")),
                ("pickup_time", models.DateTimeField()),
                ("return_time", models.DateTimeField()),
                ("status", models.CharField(choices=[("planned", "Planned"), ("picked_up", "Picked up"), ("returned", "Returned"), ("cancelled", "Cancelled")], default="planned", max_length=20)),
                ("note", models.TextField(blank=True)),
                ("reservation", models.OneToOneField(on_delete=django.db.models.deletion.CASCADE, related_name="dispatch", to="fleet.reservation")),
                ("vehicle", models.ForeignKey(on_delete=django.db.models.deletion.PROTECT, related_name="dispatches", to="fleet.vehicle")),
            ],
            options={"ordering": ["pickup_time", "vehicle__plate_number"]},
        ),
    ]
