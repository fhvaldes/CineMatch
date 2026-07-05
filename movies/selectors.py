from __future__ import annotations

from typing import Iterable

from django.db import DatabaseError

from .models import Movie


def list_api_movies():
    return Movie.objects.order_by("title")


def search_movies(query: str):
    normalized_query = (query or "").strip()
    if not normalized_query:
        return Movie.objects.none()
    return Movie.objects.filter(title__icontains=normalized_query).order_by("title")


def get_movie_by_id(movie_id: int) -> Movie:
    return Movie.objects.get(id=movie_id)


def list_distinct_genres() -> list[str]:
    genres: set[str] = set()
    try:
        stored_values: Iterable[str | None] = Movie.objects.values_list("genre", flat=True)
        for raw_value in stored_values:
            if not raw_value:
                continue
            for genre in raw_value.split(","):
                normalized_genre = genre.strip()
                if normalized_genre:
                    genres.add(normalized_genre)
    except DatabaseError:
        return []

    return sorted(genres)
