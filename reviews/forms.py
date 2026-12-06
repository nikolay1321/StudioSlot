from django import forms
from .models import Review


class ReviewForm(forms.ModelForm):

    class Meta:
        model = Review

        fields = ("rating", "comment")

        widgets = {
            "rating": forms.Select(),
            "comment": forms.Textarea(
                attrs={
                    "rows": 5,
                    "placeholder": "Share your experience with this studio...",
                }
            ),
        }

    def __init__(self, *args, **kwargs):
        self.user = kwargs.pop("user", None)
        self.studio = kwargs.pop("studio", None)

        super().__init__(*args, **kwargs)

    def clean_comment(self):
        comment = self.cleaned_data["comment"].strip()

        if len(comment) < 10:
            raise forms.ValidationError("Your review must contain at least 10 characters.")
        return comment

    def clean(self):
        cleaned_data = super().clean()

        if self.user and self.studio:

            if self.studio.owner_id == self.user.pk:
                raise forms.ValidationError("You cannot review your own studio.")

            existing_review = Review.objects.filter(
                author=self.user,
                studio=self.studio,
            ).exclude(
                pk=self.instance.pk
            )

            if existing_review.exists():
                raise forms.ValidationError("You have already reviewed this studio.")

        return cleaned_data