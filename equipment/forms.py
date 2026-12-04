from decimal import Decimal
from django import forms
from .models import Equipment, EquipmentCategory

class EquipmentCategoryForm(forms.ModelForm):
    class Meta:
        model = EquipmentCategory
        fields = ("name", "slug", "description")

        widgets = {
            "name": forms.TextInput(
                attrs={"placeholder": "Category name"}
            ),
            "slug": forms.TextInput(
                attrs={"placeholder": "category-name"}
            ),
            "description": forms.Textarea(
                attrs={"rows": 4}
            ),
        }

class EquipmentForm(forms.ModelForm):
    class Meta:
        model = Equipment

        fields = (
            "category",
            "name",
            "description",
            "daily_rate",
            "image",
            "is_available",
        )

        widgets = {
            "name": forms.TextInput(
                attrs={"placeholder": "Equipment name"}
            ),
            "description": forms.Textarea(
                attrs={
                    "rows": 5,
                    "placeholder": "Describe the equipment",
                }
            ),
            "daily_rate": forms.NumberInput(
                attrs={
                    "min": "0.01",
                    "step": "0.01",
                }
            ),
        }

    def clean_name(self):
        name = self.cleaned_data["name"].strip()

        if len(name) < 3:
            raise forms.ValidationError("Equipment name must be at least 3 characters.")

        return name

    def clean_daily_rate(self):
        daily_rate = self.cleaned_data["daily_rate"]

        if daily_rate <= Decimal("0"):
            raise forms.ValidationError(
                "Daily rate must be greater than zero."
            )

        return daily_rate

    def clean_image(self):
        image = self.cleaned_data.get("image")

        if image and hasattr(image, "size"):
            if image.size > 5 * 1024 * 1024:
                raise forms.ValidationError(
                    "Image must be smaller than 5MB."
                )

        return image

class EquipmentEditForm(EquipmentForm):
    owner_display = forms.CharField(
        label="Owner",
        required=False,
        disabled=True,
    )

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)

        if self.instance and self.instance.pk:
            self.fields["owner_display"].initial = (
                self.instance.owner.username
            )