from django import forms
from django.utils import timezone
from equipment.models import Equipment
from studios.models import Studio
from .models import Reservation


class ReservationForm(forms.ModelForm):
    start_at = forms.DateTimeField(
        label="Start Time",
        input_formats=["%Y-%m-%dT%H:%M"],
        widget=forms.DateTimeInput(
            format="%Y-%m-%dT%H:%M",
            attrs={"type": "datetime-local"},
        ),
    )

    end_at = forms.DateTimeField(
        label="End Time",
        input_formats=["%Y-%m-%dT%H:%M"],
        widget=forms.DateTimeInput(
            format="%Y-%m-%dT%H:%M",
            attrs={"type": "datetime-local"},
        ),
    )

    class Meta:
        model = Reservation

        fields = (
            "studio",
            "start_at",
            "end_at",
            "requested_equipment",
            "notes",
        )

        widgets = {
            "requested_equipment": forms.CheckboxSelectMultiple(),
            "notes": forms.Textarea(
                attrs={
                    "rows": 4,
                    "placeholder": "Additional notes for the studio",
                }
            ),
        }

    def __init__(self, *args, **kwargs):
        studio_id = kwargs.pop("studio_id", None)

        super().__init__(*args, **kwargs)

        self.fields["requested_equipment"].queryset = (
            Equipment.objects.none()
        )

        if self.instance.pk:
            selected_studio_id = self.instance.studio_id
        elif self.is_bound:
            selected_studio_id = self.data.get("studio")
        else:
            selected_studio_id = (
                studio_id or self.initial.get("studio")
            )

        if isinstance(selected_studio_id, Studio):
            selected_studio_id = selected_studio_id.pk

        if selected_studio_id and str(selected_studio_id).isdigit():
            studio = Studio.objects.filter(
                pk=selected_studio_id
            ).first()

            if studio:
                self.fields["requested_equipment"].queryset = (
                    studio.available_equipment.filter(
                        owner = studio.owner,
                        is_available=True,
                    )
                )

                if not self.is_bound and not self.instance.pk:
                    self.initial["studio"] = studio.pk


    def clean(self):
        cleaned_data = super().clean()

        studio = cleaned_data.get("studio")
        start_at = cleaned_data.get("start_at")
        end_at = cleaned_data.get("end_at")
        requested_equipment = cleaned_data.get(
            "requested_equipment"
        )

        if start_at and start_at <= timezone.now():
            self.add_error(
                "start_at",
                "The reservation must start in the future.",
            )

        if start_at and end_at:
            if end_at <= start_at:
                self.add_error(
                    "end_at",
                    "End time must be after start time.",
                )

        if studio and requested_equipment is not None:
            allowed_equipment = studio.available_equipment.filter(
                owner = studio.owner,
                is_available=True,
            )

            invalid_equipment = requested_equipment.exclude(
                pk__in=allowed_equipment.values_list("pk", flat=True)
            )

            if invalid_equipment.exists():
                self.add_error(
                    "requested_equipment",
                    "Select only equipment available in this studio.",
                )

        if studio and start_at and end_at and end_at > start_at:
            overlapping_reservations = Reservation.objects.filter(
                studio=studio,
                status=Reservation.Status.APPROVED,
                start_at__lt=end_at,
                end_at__gt=start_at,
            ).exclude(
                pk=self.instance.pk
            )

            if overlapping_reservations.exists():
                self.add_error(
                    "start_at",
                    "This studio is already booked during that period.",
                )

        return cleaned_data

class ReservationEditForm(ReservationForm):

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)

        self.fields["studio"].disabled = True