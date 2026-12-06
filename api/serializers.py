from rest_framework import serializers
from equipment.models import Equipment
from studios.models import Studio
from reservations.models import Reservation
from reviews.models import Review

class EquipmentSerializer(serializers.ModelSerializer):

    class Meta:
        model = Equipment

        fields = (
            "id",
            "name",
            "category",
            "owner",
            "daily_rate",
            "is_available",
        )

        read_only_fields = (
            "id",
            "owner",
        )

class StudioSerializer(serializers.ModelSerializer):

    class Meta:
        model = Studio

        fields = (
            "id",
            "name",
            "city",
            "address",
            "description",
            "hourly_rate",
            "capacity",
            "cover_image",
            "owner",
            "available_equipment",
        )

        read_only_fields = (
            "id",
            "owner",
            "available_equipment",
        )

class ReservationSerializer(serializers.ModelSerializer):

    class Meta:
        model = Reservation

        fields = (
            "id",
            "user",
            "studio",
            "start_at",
            "end_at",
            "requested_equipment",
            "notes",
            "status",
            "created_at",
        )

        read_only_fields = (
            "id",
            "user",
            "status",
            "created_at",
        )

class ReviewSerializer(serializers.ModelSerializer):

    author_name = serializers.CharField(
        source="author.username",
        read_only=True,
    )

    class Meta:
        model = Review

        fields = (
            "id",
            "studio",
            "author",
            "author_name",
            "rating",
            "comment",
            "created_at",
        )

        read_only_fields = (
            "id",
            "author",
            "author_name",
            "created_at",
        )

    def validate_rating(self, value):
        if not 1 <= value <= 5:
            raise serializers.ValidationError("Rating must be between 1 and 5.")

        return value

    def validate_comment(self, value):
        comment = value.strip()

        if len(comment) < 10:
            raise serializers.ValidationError("Review must contain at least 10 characters.")

        return comment

    def validate(self, attrs):
        request = self.context.get("request")

        if request is None or not request.user.is_authenticated:
            raise serializers.ValidationError("You must be logged in to submit a review.")

        studio = attrs.get("studio", self.instance.studio if self.instance else None)

        if self.instance and studio.pk != self.instance.studio_id:
            raise serializers.ValidationError("You cannot change the studio of an existing review.")

        if studio is not None:

            if studio.owner_id == request.user.pk:
                raise serializers.ValidationError("You cannot review your own studio.")

            existing_review = Review.objects.filter(
                author=request.user,
                studio=studio,
            )

            if self.instance:
                existing_review = existing_review.exclude(pk=self.instance.pk)

            if existing_review.exists():
                raise serializers.ValidationError("You have already reviewed this studio.")

        return attrs

