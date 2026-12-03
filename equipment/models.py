from django.db import models
from decimal import Decimal
from django.conf import settings
from django.core.validators import MinLengthValidator, MinValueValidator

# Create your models here.

class EquipmentCategory(models.Model):
    name = models.CharField(max_length=80, unique=True)
    slug = models.SlugField(unique=True)
    description = models.TextField(blank=True)

    class Meta:
        ordering = ["name"]
        verbose_name_plural = "Equipment categories"

    def __str__(self):
        return self.name

class Equipment(models.Model):
    owner = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="owned_equipment"
    )

    category = models.ForeignKey(
        EquipmentCategory,
        on_delete=models.PROTECT,
        related_name="equipment_items",
    )

    name = models.CharField(
        max_length=120,
        validators=[MinLengthValidator(3)],
    )

    description = models.TextField()

    daily_rate = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        validators=[MinValueValidator(Decimal("0.01"))],
    )

    image = models.ImageField(
        upload_to="equipment/",
        blank=True,
    )

    is_available = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created_at"]
        verbose_name_plural = "Equipment"


    def __str__(self):
        return self.name