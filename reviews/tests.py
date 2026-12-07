from django.test import TestCase
from decimal import Decimal
from django.contrib.auth import get_user_model
from django.contrib.auth.models import Permission
from django.urls import reverse
from studios.models import Studio
from .models import Review

# Create your tests here.

User = get_user_model()



class ReviewTests(TestCase):

    @classmethod
    def setUpTestData(cls):
        cls.host = User.objects.create_user(
            username="host",
            email="host@example.com",
        )

        cls.member = User.objects.create_user(
            username="member",
            email="member@example.com",
        )
        cls.other = User.objects.create_user(
            username="other",
            email="other@example.com",
        )

        cls.studio = Studio.objects.create(
            owner=cls.host,
            name="Test Studio",
            city="Varna",
            address="Music Street",
            description="Rehearsal studio",
            hourly_rate=Decimal("35.00"),
            capacity=5,
        )

        permissions = Permission.objects.filter(
            content_type__app_label="reviews",
            codename__in=[
                "add_review",
                "change_review",
                "delete_review",
            ],
        )

        for user in (cls.host, cls.member, cls.other):
            user.user_permissions.add(*permissions)

    def create_review(self):
        return Review.objects.create(
            studio=self.studio,
            author=self.member,
            rating=5,
            comment="Excellent rehearsal studio!",
        )

    def test_reviews_are_public(self):
        self.create_review()

        response = self.client.get(
            reverse("studios:detail", args=[self.studio.pk])
        )

        self.assertContains(response, "Excellent rehearsal studio!")

    def test_login_required(self):
        response = self.client.get(
            reverse("reviews:add", args=[self.studio.pk])
        )

        self.assertEqual(response.status_code, 302)

    def test_member_can_create_review(self):
        self.client.force_login(self.member)

        response = self.client.post(
            reverse("reviews:add", args=[self.studio.pk]),
            {"rating": 5, "comment": "Amazing rehearsal studio!"},
        )

        self.assertEqual(response.status_code, 302)
        self.assertEqual(Review.objects.count(), 1)

    def test_short_comment_is_rejected(self):
        self.client.force_login(self.member)

        self.client.post(
            reverse("reviews:add", args=[self.studio.pk]),
            {"rating": 4, "comment": "Good"},
        )

        self.assertEqual(Review.objects.count(), 0)

    def test_duplicate_review_is_rejected(self):
        self.create_review()
        self.client.force_login(self.member)

        self.client.post(
            reverse("reviews:add", args=[self.studio.pk]),
            {"rating": 4, "comment": "Another review of this studio"},
        )

        self.assertEqual(Review.objects.count(), 1)

    def test_host_cannot_review_own_studio(self):
        self.client.force_login(self.host)

        self.client.post(
            reverse("reviews:add", args=[self.studio.pk]),
            {"rating": 5, "comment": "My fantastic studio!"},
        )

        self.assertEqual(Review.objects.count(), 0)

    def test_only_author_can_edit_review(self):
        review = self.create_review()
        url = reverse("reviews:edit", args=[review.pk])

        self.client.force_login(self.other)
        self.assertEqual(self.client.get(url).status_code, 404)

        self.client.force_login(self.member)
        response = self.client.post(
            url,
            {"rating": 4, "comment": "Updated studio review!"},
        )

        self.assertEqual(response.status_code, 302)
        review.refresh_from_db()
        self.assertEqual(review.rating, 4)

    def test_only_author_can_delete_review(self):
        review = self.create_review()
        url = reverse("reviews:delete", args=[review.pk])

        self.client.force_login(self.other)
        self.assertEqual(self.client.post(url).status_code, 404)

        self.client.force_login(self.member)
        self.assertEqual(self.client.post(url).status_code, 302)
        self.assertFalse(Review.objects.filter(pk=review.pk).exists())
