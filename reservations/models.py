from django.db import models
from django.conf import settings
from django.core.exceptions import ValidationError
from django.db import models

# Create your models here.

class Reservation(models.Model):

    class Status(models.TextChoices):
        PENDING = "pending", "Pending"
        APPROVED = "approved", "Approved"
        REJECTED = "rejected", "Rejected"
        CANCELLED = "cancelled", "Cancelled"

    class ChecklistStatus(models.TextChoices):
        PENDING = "pending", "Pending"
        PROCESSING = "processing", "Processing"
        READY = "ready", "Ready"
        FAILED = "failed", "Failed"

    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="reservations",
    )

    studio = models.ForeignKey(
        "studios.Studio",
        on_delete=models.CASCADE,
        related_name="reservations",
    )

    requested_equipment = models.ManyToManyField(
        "equipment.Equipment",
        blank=True,
        related_name="reservations",
    )

    start_at = models.DateTimeField()
    end_at = models.DateTimeField()

    status = models.CharField(
        max_length=12,
        choices=Status.choices,
        default=Status.PENDING,
    )

    notes = models.TextField(blank=True)

    checklist_status = models.CharField(
        max_length=12,
        choices=ChecklistStatus.choices,
        default=ChecklistStatus.PENDING,
    )

    equipment_checklist = models.TextField(blank=True)

    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created_at"]

    def clean(self):
        super().clean()

        if self.start_at and self.end_at:
            if self.end_at <= self.start_at:
                raise ValidationError({
                    "end_at": "End time must be after start time."
                })

    def __str__(self):
        return f"{self.studio} - {self.user}"