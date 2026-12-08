
from django.conf import settings
from django.contrib.auth.models import Group
from django.db.models.signals import post_save
from django.dispatch import receiver


@receiver(post_save, sender=settings.AUTH_USER_MODEL)
def assign_member_group(sender, instance, created, **kwargs):

    if not created or instance.is_superuser:
        return

    members_group = Group.objects.filter(
        name="Members"
    ).first()

    if members_group:
        instance.groups.add(members_group)
