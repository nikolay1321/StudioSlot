from decimal import Decimal
from django import forms
from equipment.models import Equipment
from .models import Studio

class StudioForm(forms.ModelForm):
    class Meta:
        model = Studio

        fields = (
            "name",
            "city",
            "address",
            "description",
            "hourly_rate",
            "capacity",
            "cover_image",
            "available_equipment",
        )

        widgets = {
            "name": forms.TextInput(
                attrs={"placeholder": "Studio name"}
            ),
            "city": forms.TextInput(
                attrs={"placeholder": "City"}
            ),
            "address": forms.TextInput(
                attrs={"placeholder": "Studio address"}
            ),
            "description": forms.Textarea(
                attrs={
                    "rows": 5,
                    "placeholder": "Describe your studio",
                }
            ),
            "hourly_rate": forms.NumberInput(
                attrs={
                    "min": "0.01",
                    "step": "0.01",
                }
            ),
            "capacity": forms.NumberInput(
                attrs={"min": "1"}
            ),
            "available_equipment": forms.CheckboxSelectMultiple(),
        }

    def __init__(self, *args, **kwargs):
        self.user = kwargs.pop("user", None)
        super().__init__(*args, **kwargs)

        if self.user and self.user.is_authenticated:
            equipment = Equipment.objects.filter(
                owner=self.user,
                is_available=True,
            )

            self.fields["available_equipment"].queryset = equipment
        else:
            self.fields["available_equipment"].queryset = (
                Equipment.objects.none()
            )

    def clean_name(self):
        name = self.cleaned_data["name"].strip()

        if len(name) < 3:
            raise forms.ValidationError(
                "Studio name must be at least 3 characters."
            )
        return name

    def clean_hourly_rate(self):
        hourly_rate = self.cleaned_data["hourly_rate"]

        if hourly_rate <= Decimal("0"):
            raise forms.ValidationError(
                "Hourly rate must be greater than zero."
            )
        return hourly_rate

    def clean_capacity(self):
        capacity = self.cleaned_data["capacity"]

        if capacity < 1:
            raise forms.ValidationError(
                "Studio capacity must be at least 1 person."
            )
        return capacity

    def clean_cover_image(self):
        image = self.cleaned_data.get("cover_image")

        if image and hasattr(image, "size"):
            if image.size > 5 * 1024 * 1024:
                raise forms.ValidationError(
                    "Image must be smaller than 5MB."
                )

        return image

class StudioEditForm(StudioForm):
    owner_display = forms.CharField(
        label = "Studio Owner",
        required = False,
        disabled = True,
    )

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)

        if self.instance and self.instance.pk:
            self.fields["owner_display"].initial = self.instance.owner.username