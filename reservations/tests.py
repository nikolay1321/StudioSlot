from datetime import timedelta
from decimal import Decimal
from unittest.mock import patch

from django.contrib.auth import get_user_model
from django.contrib.auth.models import Permission
from django.test import TestCase
from django.urls import reverse
from django.utils import timezone
from studios.models import Studio
from .models import Reservation
from .tasks import generate_equipment_checklist

# Create your tests here.

User = get_user_model()


class ReservationTests(TestCase):

    def setUp(self):
        self.host = User.objects.create_user(
            username="test_host",
            email="host@example.com",
            password="TestPassword123!",
        )

        self.member = User.objects.create_user(
            username="test_member",
            email="member@example.com",
            password="TestPassword123!",
        )

        self.other_member = User.objects.create_user(
            username="other_member",
            email="other@example.com",
            password="TestPassword123!",
        )

        self.studio = Studio.objects.create(
            owner=self.host,
            name="Test Rehearsal Studio",
            city="Varna",
            address="10 Music Street",
            description="A professional rehearsal studio.",
            hourly_rate=Decimal("35.00"),
            capacity=6,
        )

        self.start = timezone.now() + timedelta(days=10)
        self.end = self.start + timedelta(hours=2)

        self.reservation = Reservation.objects.create(
            user=self.member,
            studio=self.studio,
            start_at=self.start,
            end_at=self.end,
            status=Reservation.Status.PENDING,
            notes="Band rehearsal",
        )

        for user in (self.member, self.other_member):
            for codename in (
                "add_reservation",
                "change_reservation",
                "delete_reservation",
            ):
                permission = Permission.objects.get(
                    content_type__app_label = "reservations",
                    codename=codename,
                )
                user.user_permissions.add(permission)

        host_permission = Permission.objects.get(
            content_type__app_label="studios",
            codename="change_studio",
        )
        self.host.user_permissions.add(host_permission)

    def form_data(self, start=None, end=None, notes="New booking"):
        start = start or self.start
        end = end or self.end

        return {
            "studio": self.studio.pk,
            "start_at": timezone.localtime(start).strftime(
                "%Y-%m-%dT%H:%M"
            ),
            "end_at": timezone.localtime(end).strftime(
                "%Y-%m-%dT%H:%M"
            ),
            "notes": notes,
            "requested_equipment": [],
        }

    def test_checklist_generated_for_approved_reservation(self):
        self.reservation.status = Reservation.Status.APPROVED
        self.reservation.save(update_fields=["status"])

        generate_equipment_checklist.run(
            self.reservation.pk
        )

        self.reservation.refresh_from_db()

        self.reservation.refresh_from_db()

        self.assertIn(
            "STUDIO PREPARATION",
            self.reservation.equipment_checklist,
        )

        self.assertIn(
            "FINAL CHECKS",
            self.reservation.equipment_checklist,
        )

    def test_checklist_not_generated_for_pending_reservation(self):
        result = generate_equipment_checklist.run(
            self.reservation.pk
        )

        self.reservation.refresh_from_db()

        self.assertEqual(
            result,
            "Reservation is not approved.",
        )

        self.assertFalse(
            self.reservation.equipment_checklist
        )

    def test_checklist_handles_missing_reservation(self):
        result = generate_equipment_checklist.run(999999)

        self.assertEqual(
            result,
            "Reservation not found.",
        )

    def test_reservation_list_requires_login(self):
        response = self.client.get(
            reverse("reservations:list")
        )

        self.assertEqual(response.status_code, 302)

    def test_member_can_see_own_reservation(self):
        self.client.force_login(self.member)

        response = self.client.get(
            reverse("reservations:list")
        )

        self.assertEqual(response.status_code, 200)

        self.assertIn(
            self.reservation,
            response.context["reservation_list"],
        )

    def test_other_member_cannot_see_reservation_in_list(self):
        self.client.force_login(self.other_member)

        response = self.client.get(
            reverse("reservations:list")
        )

        self.assertEqual(response.status_code, 200)

        self.assertNotIn(
            self.reservation,
            response.context["reservation_list"],
        )

    def test_other_member_cannot_open_reservation(self):
        self.client.force_login(self.other_member)

        response = self.client.get(
            reverse(
                "reservations:detail",
                args=[self.reservation.pk],
            )
        )

        self.assertEqual(response.status_code, 404)

    def test_studio_owner_can_view_booking_request(self):
        self.client.force_login(self.host)

        response = self.client.get(
            reverse(
                "reservations:detail",
                args=[self.reservation.pk],
            )
        )

        self.assertEqual(response.status_code, 200)

    def test_member_can_create_reservation(self):
        self.client.force_login(self.member)

        response = self.client.post(
            reverse("reservations:add"),
            data=self.form_data(
                start=self.start + timedelta(days=1),
                end=self.end + timedelta(days=1),
            ),
        )

        self.assertEqual(response.status_code, 302)

        self.assertEqual(
            Reservation.objects.filter(
                user=self.member
            ).count(),
            2,
        )

    def test_cannot_create_reservation_in_past(self):
        self.client.force_login(self.member)

        old_start = timezone.now() - timedelta(days=2)
        old_end = old_start + timedelta(hours=2)

        response = self.client.post(
            reverse("reservations:add"),
            data=self.form_data(
                start=old_start,
                end=old_end,
            ),
        )

        self.assertEqual(response.status_code, 200)

        self.assertEqual(
            Reservation.objects.count(),
            1,
        )

    def test_end_time_must_be_after_start_time(self):
        self.client.force_login(self.member)

        response = self.client.post(
            reverse("reservations:add"),
            data=self.form_data(
                start=self.start,
                end=self.start - timedelta(hours=1),
            ),
        )

        self.assertEqual(response.status_code, 200)

        self.assertEqual(
            Reservation.objects.count(),
            1,
        )

    def test_cannot_book_over_approved_reservation(self):
        self.reservation.status = Reservation.Status.APPROVED
        self.reservation.save(update_fields=["status"])

        self.client.force_login(self.other_member)

        response = self.client.post(
            reverse("reservations:add"),
            data=self.form_data(),
        )

        self.assertEqual(response.status_code, 200)

        self.assertEqual(
            Reservation.objects.count(),
            1,
        )

    def test_member_can_edit_pending_reservation(self):
        self.client.force_login(self.member)

        response = self.client.post(
            reverse(
                "reservations:edit",
                args=[self.reservation.pk],
            ),
            data=self.form_data(notes="Updated rehearsal"),
        )

        self.assertEqual(response.status_code, 302)

        self.reservation.refresh_from_db()

        self.assertEqual(
            self.reservation.notes,
            "Updated rehearsal",
        )

    def test_other_member_cannot_edit_reservation(self):
        self.client.force_login(self.other_member)

        response = self.client.get(
            reverse(
                "reservations:edit",
                args=[self.reservation.pk],
            )
        )

        self.assertEqual(response.status_code, 404)

    def test_approved_reservation_cannot_be_edited(self):
        self.reservation.status = Reservation.Status.APPROVED
        self.reservation.save(update_fields=["status"])

        self.client.force_login(self.member)

        response = self.client.get(
            reverse(
                "reservations:edit",
                args=[self.reservation.pk],
            )
        )

        self.assertEqual(response.status_code, 404)

    def test_member_can_delete_pending_reservation(self):
        self.client.force_login(self.member)

        response = self.client.post(
            reverse(
                "reservations:delete",
                args=[self.reservation.pk],
            )
        )

        self.assertEqual(response.status_code, 302)

        self.assertFalse(
            Reservation.objects.filter(
                pk=self.reservation.pk
            ).exists()
        )

    def test_approved_reservation_cannot_be_deleted(self):
        self.reservation.status = Reservation.Status.APPROVED
        self.reservation.save(update_fields=["status"])

        self.client.force_login(self.member)

        response = self.client.post(
            reverse(
                "reservations:delete",
                args=[self.reservation.pk],
            )
        )

        self.assertEqual(response.status_code, 404)

        self.assertTrue(
            Reservation.objects.filter(
                pk=self.reservation.pk
            ).exists()
        )

    @patch(
        "reservations.views."
        "generate_equipment_checklist.delay_on_commit"
    )
    def test_host_can_approve_reservation(self, mock_task):
        self.client.force_login(self.host)

        response = self.client.post(
            reverse(
                "reservations:decision",
                args=[self.reservation.pk],
            ),
            {"action": "approve"},
        )

        self.assertEqual(response.status_code, 302)

        self.reservation.refresh_from_db()

        self.assertEqual(
            self.reservation.status,
            Reservation.Status.APPROVED,
        )

        mock_task.assert_called_once_with(
            self.reservation.pk
        )

    @patch(
        "reservations.views."
        "generate_equipment_checklist.delay_on_commit"
    )
    def test_host_can_reject_reservation(self, mock_task):
        self.client.force_login(self.host)

        response = self.client.post(
            reverse(
                "reservations:decision",
                args=[self.reservation.pk],
            ),
            {"action": "reject"},
        )

        self.assertEqual(response.status_code, 302)

        self.reservation.refresh_from_db()

        self.assertEqual(
            self.reservation.status,
            Reservation.Status.REJECTED,
        )

        mock_task.assert_not_called()

    def test_member_cannot_approve_reservation(self):
        self.client.force_login(self.member)

        response = self.client.post(
            reverse(
                "reservations:decision",
                args=[self.reservation.pk],
            ),
            {"action": "approve"},
        )

        self.assertIn(
            response.status_code,
            (302, 403, 404),
        )

        self.reservation.refresh_from_db()

        self.assertEqual(
            self.reservation.status,
            Reservation.Status.PENDING,
        )

    def test_overlapping_reservation_cannot_be_approved(self):
        Reservation.objects.create(
            user=self.other_member,
            studio=self.studio,
            start_at=self.start,
            end_at=self.end,
            status=Reservation.Status.APPROVED,
        )
        self.client.force_login(self.host)

        response = self.client.post(
            reverse(
                "reservations:decision",
                args=[self.reservation.pk],
            ),
            {"action": "approve"},
        )

        self.assertEqual(response.status_code, 302)

        self.reservation.refresh_from_db()

        self.assertEqual(
            self.reservation.status,
            Reservation.Status.PENDING,
        )

    def test_studios_api_is_public(self):
        response = self.client.get("/api/studios/")

        self.assertEqual(response.status_code, 200)

    def test_reservations_api_required_login(self):
        response = self.client.get("/api/reservations/")

        self.assertIn(
            response.status_code,
            (401, 403),
        )

    def test_reservations_api_hides_other_users_bookings(self):
        self.client.force_login(self.other_member)

        response = self.client.get("/api/reservations/")

        self.assertEqual(response.status_code, 200)

        self.assertEqual(
            len(response.data),
            0,
        )
