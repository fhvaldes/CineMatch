from __future__ import annotations

from django.contrib.auth.models import AnonymousUser, User

from ..models import UserProfile


def get_or_create_profile(user: User) -> UserProfile:
    profile, _ = UserProfile.objects.get_or_create(user=user)
    return profile


def get_preferred_genre(user: User | AnonymousUser) -> str:
    if not getattr(user, "is_authenticated", False):
        return ""
    profile = get_or_create_profile(user)
    return (profile.preferred_genre or "").strip()
