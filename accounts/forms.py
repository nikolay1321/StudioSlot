from django import forms
from django.contrib.auth.forms import UserCreationForm
from django.contrib.auth.models import Group
from .models import Account

ROLE_CHOICES = [
    ("member", "Musician / Member"),
    ("host", "Studio Host"),
]

class AccountRegistrationForm(UserCreationForm):
    role = forms.ChoiceField(
        choices=ROLE_CHOICES,
        label="Account Type"
    )

    class Meta(UserCreationForm.Meta):
        model = Account
        fields = ("username", "email", "display_name")

    def clean_email(self):
        email = self.cleaned_data["email"].strip().lower()

        if Account.objects.filter(email__iexact=email).exists():
            raise forms.ValidationError(
                "An account with this email already exists."
            )

        return email

    def save(self, commit=True):
        user = super().save(commit=False)

        if commit:
            user.save()

            role = self.cleaned_data["role"]

            if role == 'host':
                group_name = "Studio Hosts"
            else:
                group_name = "Members"

            group, created = Group.objects.get_or_create(
                name = group_name
            )

            user.groups.add(group)

        return user


class AccountProfileForm(forms.ModelForm):
    class Meta:
        model = Account
        fields = ("display_name", "email", "bio", "avatar",)

    def clean_email(self):
        email = self.cleaned_data["email"].strip().lower()

        existing_account = Account.objects.filter(
            email__iexact=email
        ).exclude(
            pk=self.instance.pk
        )

        if existing_account.exists():
            raise forms.ValidationError(
                "This email address is already in use."
            )

        return email

