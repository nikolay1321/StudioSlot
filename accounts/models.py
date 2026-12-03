from django.db import models
from django.contrib.auth.models import AbstractUser

# Create your models here.

class Account(AbstractUser):
    display_name = models.CharField(
        max_length=60,
        blank=True,
    )

    email = models.EmailField(
        unique=True,
    )

    bio = models.TextField(
        blank=True,
    )

    avatar = models.ImageField(
        upload_to="avatars/",
        blank=True,
    )

    def __str__(self):
        return self.username