from django import template
from django.db.models import Avg, Count

register = template.Library()

@register.filter(name="rating_stars")
def rating_stars(rating):

    try:
        rating = int(rating)
    except (TypeError, ValueError):
        return "☆☆☆☆☆"

    rating = max(0, min(rating, 5))

    filled_stars = "★" * rating
    empty_stars = "☆" * (5 - rating)

    return filled_stars + empty_stars

@register.simple_tag
def studio_rating_summary(studio):
    statistics = studio.reviews.aggregate(
        average=Avg("rating"),
        total=Count("id"),
    )

    total = statistics["total"]
    average = statistics["average"]

    if total == 0:
        return "No ratings yet"

    review_word = "review" if total == 1 else "reviews"

    return (
        f"{average:.1f}/5 from {total} {review_word}"
    )