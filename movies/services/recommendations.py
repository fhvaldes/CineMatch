from __future__ import annotations

from django.contrib.auth.models import AnonymousUser, User

from ..models import Movie
from .catalog import list_featured_movies, pick_random_movies
from .profiles import get_preferred_genre


def recommend_movies_for_user(user: User | AnonymousUser, limit: int = 10) -> list[Movie]:
    preferred_genre = get_preferred_genre(user)
    if preferred_genre:
        matching_movies = Movie.objects.filter(genre__icontains=preferred_genre).order_by("id")
        recommended_movies = pick_random_movies(matching_movies, limit=limit)
        if recommended_movies:
            return recommended_movies
    return list_featured_movies(limit=limit)
