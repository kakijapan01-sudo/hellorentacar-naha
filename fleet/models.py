from django.core.exceptions import ValidationError
from django.db import models


class Vehicle(models.Model):
    class Status(models.TextChoices):
        AVAILABLE = "available", "Available"
        RESERVED = "reserved", "Reserved"
        DISPATCHED = "dispatched", "Dispatched"
        REPAIR = "repair", "Repair"
        INACTIVE = "inactive", "Inactive"

    class BatteryStatus(models.TextChoices):
        GOOD = "good", "Good"
        CHECK = "check", "Needs check"
        REPLACE = "replace", "Needs replacement"

    class TireStatus(models.TextChoices):
        GOOD = "good", "Good"
        CHECK = "check", "Needs check"
        REPLACE = "replace", "Needs replacement"

    plate_number = models.CharField(max_length=32, unique=True)
    car_type = models.CharField(max_length=80)
    color = models.CharField(max_length=40, blank=True)
    status = models.CharField(
        max_length=20,
        choices=Status.choices,
        default=Status.AVAILABLE,
    )
    shaken_date = models.DateField(null=True, blank=True)
    six_month_check_date = models.DateField(null=True, blank=True)
    battery_status = models.CharField(
        max_length=20,
        choices=BatteryStatus.choices,
        default=BatteryStatus.GOOD,
    )
    tire_status = models.CharField(
        max_length=20,
        choices=TireStatus.choices,
        default=TireStatus.GOOD,
    )
    note = models.TextField(blank=True)

    class Meta:
        ordering = ["plate_number"]

    def __str__(self):
        return f"{self.plate_number} ({self.car_type})"


class Reservation(models.Model):
    class Insurance(models.TextChoices):
        NONE = "none", "None"
        BASIC = "basic", "Basic"
        FULL = "full", "Full"

    order_number = models.CharField(max_length=64, unique=True)
    platform = models.CharField(max_length=80)
    customer_name = models.CharField(max_length=120)
    phone = models.CharField(max_length=40, blank=True)
    flight_number = models.CharField(max_length=40, blank=True)
    pickup_time = models.DateTimeField()
    return_time = models.DateTimeField()
    car_type = models.CharField(max_length=80)
    price = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    insurance = models.CharField(
        max_length=20,
        choices=Insurance.choices,
        default=Insurance.NONE,
    )
    note = models.TextField(blank=True)

    class Meta:
        ordering = ["pickup_time", "order_number"]

    def clean(self):
        if self.pickup_time and self.return_time and self.return_time <= self.pickup_time:
            raise ValidationError({"return_time": "Return time must be after pickup time."})

    def __str__(self):
        return f"{self.order_number} - {self.customer_name}"


class Dispatch(models.Model):
    class Status(models.TextChoices):
        PLANNED = "planned", "Planned"
        PICKED_UP = "picked_up", "Picked up"
        RETURNED = "returned", "Returned"
        CANCELLED = "cancelled", "Cancelled"

    reservation = models.OneToOneField(
        Reservation,
        on_delete=models.CASCADE,
        related_name="dispatch",
    )
    vehicle = models.ForeignKey(
        Vehicle,
        on_delete=models.PROTECT,
        related_name="dispatches",
    )
    pickup_time = models.DateTimeField()
    return_time = models.DateTimeField()
    status = models.CharField(
        max_length=20,
        choices=Status.choices,
        default=Status.PLANNED,
    )
    note = models.TextField(blank=True)

    class Meta:
        ordering = ["pickup_time", "vehicle__plate_number"]
        verbose_name_plural = "Dispatches"

    def clean(self):
        errors = {}

        if self.pickup_time and self.return_time and self.return_time <= self.pickup_time:
            errors["return_time"] = "Return time must be after pickup time."

        if self.reservation_id and self.pickup_time and self.return_time:
            if (
                self.pickup_time != self.reservation.pickup_time
                or self.return_time != self.reservation.return_time
            ):
                errors["pickup_time"] = (
                    "Dispatch pickup and return times must match the reservation times."
                )

        if self.vehicle_id and self.pickup_time and self.return_time:
            overlapping_dispatch = (
                Dispatch.objects.filter(
                    vehicle=self.vehicle,
                    pickup_time__lt=self.return_time,
                    return_time__gt=self.pickup_time,
                )
                .exclude(pk=self.pk)
                .exclude(status=Dispatch.Status.CANCELLED)
                .first()
            )
            if overlapping_dispatch:
                errors["vehicle"] = (
                    f"{self.vehicle} is already assigned to "
                    f"{overlapping_dispatch.reservation} during this time."
                )

            if self.vehicle.status == Vehicle.Status.REPAIR:
                errors["vehicle"] = f"{self.vehicle} is marked as under repair."

            overlapping_repair = (
                Repair.objects.filter(
                    vehicle=self.vehicle,
                    start_date__lte=self.return_time.date(),
                )
                .exclude(status__in=[Repair.Status.FINISHED, Repair.Status.CANCELLED])
                .filter(models.Q(finish_date__isnull=True) | models.Q(finish_date__gte=self.pickup_time.date()))
                .first()
            )
            if overlapping_repair:
                errors["vehicle"] = (
                    f"{self.vehicle} is under repair at {overlapping_repair.repair_shop} "
                    "during this time."
                )

        if errors:
            raise ValidationError(errors)

    def save(self, *args, **kwargs):
        self.full_clean()
        super().save(*args, **kwargs)

    def __str__(self):
        return f"{self.reservation} -> {self.vehicle}"


class Repair(models.Model):
    class Status(models.TextChoices):
        PLANNED = "planned", "Planned"
        IN_PROGRESS = "in_progress", "In progress"
        FINISHED = "finished", "Finished"
        CANCELLED = "cancelled", "Cancelled"

    vehicle = models.ForeignKey(
        Vehicle,
        on_delete=models.PROTECT,
        related_name="repairs",
    )
    repair_shop = models.CharField(max_length=120)
    problem = models.TextField()
    start_date = models.DateField()
    finish_date = models.DateField(null=True, blank=True)
    cost = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    status = models.CharField(
        max_length=20,
        choices=Status.choices,
        default=Status.PLANNED,
    )
    note = models.TextField(blank=True)

    class Meta:
        ordering = ["-start_date", "vehicle__plate_number"]

    def clean(self):
        if self.finish_date and self.finish_date < self.start_date:
            raise ValidationError({"finish_date": "Finish date cannot be before start date."})

    def __str__(self):
        return f"{self.vehicle} - {self.repair_shop}"
