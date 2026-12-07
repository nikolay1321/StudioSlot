from django.test import TestCase
from decimal import Decimal
from django.urls import reverse
from django.test import TestCase
from django.contrib.auth import get_user_model
from django.contrib.auth.models import Permission
from .models import Studio

# Create your tests here.

User = get_user_model()

class StudioTests(TestCase):

    def setUp(self):
        self.host = User.objects.create_user(
            username="studio_host",
            email="host@example.com",
            password="TestPassword123!",
        )

        self.other_host = User.objects.create_user(
            username="other_host",
            email="other@example.com",
            password="TestPassword123!",
        )

        self.member = User.objects.create_user(
            username="studio_member",
            email="member@example.com",
            password="TestPassword123!",
        )

        for codename in (
            "add_studio",
            "change_studio",
            "delete_studio",
        ):
            permission = Permission.objects.get(
                content_type__app_label="studios",
                codename=codename,
            )
            self.host.user_permissions.add(permission)

        for codename in (
            "change_studio",
            "delete_studio",
        ):
            permission = Permission.objects.get(
                content_type__app_label="studios",
                codename=codename,
            )
            self.other_host.user_permissions.add(permission)

        self.studio = Studio.objects.create(
            owner=self.host,
            name="SoundWave Test Studio",
            city="Varna",
            address="10 Music Street",
            description="Professional rehearsal room.",
            hourly_rate=Decimal("35.00"),
            capacity=6,
        )

    def studio_data(self, name="New Rehearsal Studio"):
        return {
            "name": name,
            "city": "Sofia",
            "address": "15 Studio Street",
            "description": "A fully equipped rehearsal studio.",
            "hourly_rate": "45.00",
            "capacity": "5",
        }

    def test_studio_list_is_public(self):
        response = self.client.get(
            reverse("studios:list")
        )

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, self.studio.name)

    def test_studio_detail_is_public(self):
        response = self.client.get(
            reverse("studios:detail", args=[self.studio.pk])
        )

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, self.studio.name)

    def test_studio_creation_requires_login(self):
        response = self.client.get(
            reverse("studios:add")
        )

        self.assertEqual(response.status_code, 302)

    def test_member_cannot_create_studio(self):
        self.client.force_login(self.member)

        response = self.client.post(
            reverse("studios:add"),
            data=self.studio_data(),
        )

        self.assertEqual(response.status_code, 403)
        self.assertEqual(Studio.objects.count(), 1)

    def test_host_can_create_studio(self):
        self.client.force_login(self.host)

        response = self.client.post(
            reverse("studios:add"),
            data=self.studio_data(),
        )

        self.assertEqual(response.status_code, 302)

        new_studio = Studio.objects.get(
            name="New Rehearsal Studio"
        )

        self.assertEqual(new_studio.owner, self.host)

    def test_host_can_edit_own_studio(self):
        self.client.force_login(self.host)

        response = self.client.post(
            reverse("studios:edit", args=[self.studio.pk]),
            data=self.studio_data(name="Updated SoundWave Studio"),
        )

        self.assertEqual(response.status_code, 302)

        self.studio.refresh_from_db()

        self.assertEqual(
            self.studio.name,
            "Updated SoundWave Studio",
        )

    def test_other_host_cannot_edit_studio(self):
        self.client.force_login(self.other_host)

        response = self.client.get(
            reverse("studios:edit", args=[self.studio.pk])
        )

        self.assertEqual(response.status_code, 404)

    def test_other_host_cannot_delete_studio(self):
        self.client.force_login(self.other_host)

        response = self.client.post(
            reverse("studios:delete", args=[self.studio.pk])
        )

        self.assertEqual(response.status_code, 404)
        self.assertTrue(
            Studio.objects.filter(pk=self.studio.pk).exists()
        )

    def test_host_can_delete_own_studio(self):
        self.client.force_login(self.host)

        response = self.client.post(
            reverse("studios:delete", args=[self.studio.pk])
        )

        self.assertEqual(response.status_code, 302)
        self.assertFalse(
            Studio.objects.filter(pk=self.studio.pk).exists()
        )

    def test_studio_search(self):
        response = self.client.get(
            reverse("studios:list"),
            {"q":"SoundWave"}
        )

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "SoundWave")
