from __future__ import annotations

import random

from django.db.models import QuerySet

from ..models import Movie


def pick_random_movies(queryset: QuerySet[Movie], limit: int = 10) -> list[Movie]:
    movie_ids = list(queryset.values_list("id", flat=True))
    if not movie_ids:
        return []

    selected_ids = random.sample(movie_ids, min(limit, len(movie_ids)))
    movies_by_id = Movie.objects.in_bulk(selected_ids)
    return [movies_by_id[movie_id] for movie_id in selected_ids if movie_id in movies_by_id]


def list_featured_movies(limit: int = 10) -> list[Movie]:
    return pick_random_movies(Movie.objects.order_by("id"), limit=limit)
