from datetime import timedelta

from django.core.exceptions import ValidationError
from django.test import TestCase
from django.utils import timezone

from .models import Dispatch, Repair, Reservation, Vehicle


class FleetModelTests(TestCase):
    def setUp(self):
        self.now = timezone.now().replace(second=0, microsecond=0)

    def create_vehicle(self, plate_number="1095", status=Vehicle.Status.AVAILABLE):
        return Vehicle.objects.create(
            plate_number=plate_number,
            car_type="Yaris",
            color="White",
            status=status,
        )

    def create_reservation(self, order_number="TEST001", start_offset=0, duration_hours=24):
        pickup_time = self.now + timedelta(hours=start_offset)
        return_time = pickup_time + timedelta(hours=duration_hours)
        return Reservation.objects.create(
            order_number=order_number,
            platform="direct",
            customer_name="Test",
            pickup_time=pickup_time,
            return_time=return_time,
            car_type="Yaris",
            price=0,
        )

    def test_create_vehicle_success(self):
        vehicle = self.create_vehicle()

        self.assertEqual(vehicle.plate_number, "1095")
        self.assertEqual(vehicle.status, Vehicle.Status.AVAILABLE)

    def test_create_reservation_success(self):
        reservation = self.create_reservation()

        self.assertEqual(reservation.order_number, "TEST001")
        self.assertEqual(reservation.car_type, "Yaris")

    def test_create_dispatch_success(self):
        vehicle = self.create_vehicle()
        reservation = self.create_reservation()

        dispatch = Dispatch.objects.create(
            reservation=reservation,
            vehicle=vehicle,
            pickup_time=reservation.pickup_time,
            return_time=reservation.return_time,
        )

        self.assertEqual(dispatch.vehicle, vehicle)
        self.assertEqual(dispatch.reservation, reservation)

    def test_overlapping_dispatch_for_same_vehicle_fails(self):
        vehicle = self.create_vehicle()
        first_reservation = self.create_reservation(order_number="TEST001", start_offset=0)
        second_reservation = self.create_reservation(order_number="TEST002", start_offset=12)

        Dispatch.objects.create(
            reservation=first_reservation,
            vehicle=vehicle,
            pickup_time=first_reservation.pickup_time,
            return_time=first_reservation.return_time,
        )

        with self.assertRaises(ValidationError):
            Dispatch.objects.create(
                reservation=second_reservation,
                vehicle=vehicle,
                pickup_time=second_reservation.pickup_time,
                return_time=second_reservation.return_time,
            )

    def test_vehicle_with_repair_status_cannot_be_dispatched(self):
        vehicle = self.create_vehicle(status=Vehicle.Status.REPAIR)
        reservation = self.create_reservation()

        with self.assertRaises(ValidationError):
            Dispatch.objects.create(
                reservation=reservation,
                vehicle=vehicle,
                pickup_time=reservation.pickup_time,
                return_time=reservation.return_time,
            )

    def test_vehicle_with_unfinished_repair_cannot_be_dispatched(self):
        vehicle = self.create_vehicle()
        reservation = self.create_reservation()
        Repair.objects.create(
            vehicle=vehicle,
            repair_shop="Test Shop",
            problem="Inspection",
            start_date=reservation.pickup_time.date(),
            status=Repair.Status.IN_PROGRESS,
        )

        with self.assertRaises(ValidationError):
            Dispatch.objects.create(
                reservation=reservation,
                vehicle=vehicle,
                pickup_time=reservation.pickup_time,
                return_time=reservation.return_time,
            )
