"""إشارات Django لإنشاء الكائنات المرتبطة بالمستخدم تلقائياً.

عند إنشاء User جديد، يتم إنشاء Profile + Subscription + NotificationPreference
مرة واحدة، بدل الاعتماد على ensure_profile في كل view (والذي يبقى كـ fallback).
"""
from django.contrib.auth.models import User
from django.db.models.signals import post_save
from django.dispatch import receiver

from .models import NotificationPreference, Profile, Subscription


MANAGEMENT_ROLES = (
    "User Manager",
    "Content Manager",
    "Moderator",
    "Support Agent",
    "Finance Manager",
    "Analyst",
)


@receiver(post_save, sender=User)
def create_user_related(sender, instance, created, **kwargs):
    # Idempotent for both new and legacy users.
    Profile.objects.get_or_create(user=instance)
    Subscription.objects.get_or_create(user=instance)
    NotificationPreference.objects.get_or_create(user=instance)


def ensure_management_groups(sender, **kwargs):
    from django.contrib.auth.models import Group

    for role in MANAGEMENT_ROLES:
        Group.objects.get_or_create(name=role)
