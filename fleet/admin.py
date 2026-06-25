from django.contrib import admin

from .models import Dispatch, Repair, Reservation, Vehicle


@admin.register(Vehicle)
class VehicleAdmin(admin.ModelAdmin):
    list_display = (
        "plate_number",
        "car_type",
        "color",
        "status",
        "shaken_date",
        "six_month_check_date",
        "battery_status",
        "tire_status",
    )
    list_filter = ("status", "car_type", "battery_status", "tire_status")
    search_fields = ("plate_number", "car_type", "color", "note")


@admin.register(Reservation)
class ReservationAdmin(admin.ModelAdmin):
    list_display = (
        "order_number",
        "platform",
        "customer_name",
        "pickup_time",
        "return_time",
        "car_type",
        "price",
        "insurance",
    )
    list_filter = ("platform", "car_type", "insurance", "pickup_time")
    search_fields = ("order_number", "customer_name", "phone", "flight_number", "note")
    date_hierarchy = "pickup_time"


@admin.register(Dispatch)
class DispatchAdmin(admin.ModelAdmin):
    list_display = (
        "reservation",
        "vehicle",
        "pickup_time",
        "return_time",
        "status",
    )
    list_filter = ("status", "vehicle__car_type", "pickup_time")
    search_fields = (
        "reservation__order_number",
        "reservation__customer_name",
        "vehicle__plate_number",
        "note",
    )
    autocomplete_fields = ("reservation", "vehicle")
    date_hierarchy = "pickup_time"


@admin.register(Repair)
class RepairAdmin(admin.ModelAdmin):
    list_display = (
        "vehicle",
        "repair_shop",
        "start_date",
        "finish_date",
        "cost",
        "status",
    )
    list_filter = ("status", "repair_shop", "start_date")
    search_fields = ("vehicle__plate_number", "repair_shop", "problem", "note")
    autocomplete_fields = ("vehicle",)
    date_hierarchy = "start_date"
