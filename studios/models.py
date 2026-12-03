from django.db import models
from decimal import Decimal
from django.conf import settings
from django.core.validators import MinValueValidator

# Create your models here.

class Studio(models.Model):
    owner = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="owned_studios",
    )

    name = models.CharField(max_length=120)
    city = models.CharField(max_length=100)
    address = models.CharField(max_length=200)
    description = models.TextField()

    hourly_rate = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        validators=[MinValueValidator(Decimal("0.01"))],
    )

    capacity = models.PositiveIntegerField(
        validators=[MinValueValidator(1)],
    )

    cover_image = models.ImageField(
        upload_to="studios/",
        blank=True,
    )

    available_equipment = models.ManyToManyField(
        "equipment.Equipment",
        blank=True,
        related_name="studios",
    )

    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created_at"]

    def __str__(self):
        return self.name