from django.db import models
from django.conf import settings
from django.core.validators import MinLengthValidator

# Create your models here.

class Review(models.Model):

    class Rating(models.IntegerChoices):
        ONE = 1, "1 Star"
        TWO = 2, "2 Stars"
        THREE = 3, "3 Stars"
        FOUR = 4, "4 Stars"
        FIVE = 5, "5 Stars"

    author = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="reviews",
    )

    studio = models.ForeignKey(
        "studios.Studio",
        on_delete=models.CASCADE,
        related_name="reviews",
    )

    rating = models.PositiveSmallIntegerField(
        choices=Rating.choices,
    )

    comment = models.TextField(
        validators=[MinLengthValidator(10)],
    )

    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created_at"]
        constraints = [
            models.UniqueConstraint(
                fields=["author", "studio"],
                name="unique_review_per_author_studio",
            ),
        ]

    def __str__(self):
        return f"{self.author} - {self.studio} ({self.rating}/5)"