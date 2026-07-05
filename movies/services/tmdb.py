from __future__ import annotations

import os
from dataclasses import dataclass, field
from typing import Any

import requests


DEFAULT_LANGUAGE = "es-ES"
DEFAULT_TIMEOUT_SECONDS = 10

SAMPLE_MOVIES: list[dict[str, Any]] = [
    {
        "tmdb_id": 900001,
        "title": "Inception",
        "overview": "Un ladron especializado en extraer secretos del subconsciente es reclutado para implantar una idea.",
        "release_date": "2010-07-16",
        "genre": "Ciencia ficcion",
        "director": "Christopher Nolan",
        "poster_url": "https://image.tmdb.org/t/p/w500/edv5CZvWj09upOsy2Y6IwDhK8bt.jpg",
    },
    {
        "tmdb_id": 900002,
        "title": "Interstellar",
        "overview": "Un equipo de exploradores viaja a traves de un agujero de gusano en busca del futuro de la humanidad.",
        "release_date": "2014-11-07",
        "genre": "Ciencia ficcion",
        "director": "Christopher Nolan",
        "poster_url": "https://image.tmdb.org/t/p/w500/gEU2QniE6E77NI6lCU6MxlNBvIx.jpg",
    },
    {
        "tmdb_id": 900003,
        "title": "Parasite",
        "overview": "Una familia con pocos recursos se infiltra en la vida de una familia adinerada con consecuencias inesperadas.",
        "release_date": "2019-05-30",
        "genre": "Thriller",
        "director": "Bong Joon-ho",
        "poster_url": "https://image.tmdb.org/t/p/w500/7IiTTgloJzvGI1TAYymCfbfl3vT.jpg",
    },
    {
        "tmdb_id": 900004,
        "title": "La La Land",
        "overview": "Un pianista de jazz y una aspirante a actriz viven un romance mientras persiguen sus suenos.",
        "release_date": "2016-12-09",
        "genre": "Romance",
        "director": "Damien Chazelle",
        "poster_url": "https://image.tmdb.org/t/p/w500/uDO8zWDhfWwoFdKS4fzkUJt0Rf0.jpg",
    },
    {
        "tmdb_id": 900005,
        "title": "Mad Max: Fury Road",
        "overview": "En un paramo postapocaliptico, Max se une a Furiosa para escapar de un tirano.",
        "release_date": "2015-05-15",
        "genre": "Accion",
        "director": "George Miller",
        "poster_url": "https://image.tmdb.org/t/p/w500/8tZYtuWezp8JbcsvHYO0O46tFbo.jpg",
    },
    {
        "tmdb_id": 900006,
        "title": "Coco",
        "overview": "Un nino apasionado por la musica viaja a la Tierra de los Muertos para descubrir su herencia familiar.",
        "release_date": "2017-11-22",
        "genre": "Animacion",
        "director": "Lee Unkrich",
        "poster_url": "https://image.tmdb.org/t/p/w500/gGEsBPAijhVUFoiNpgZXqRVWJt2.jpg",
    },
]


class TMDBClientError(Exception):
    """Raised when the TMDB client cannot complete a request."""


@dataclass
class TMDBClient:
    api_key: str
    language: str = DEFAULT_LANGUAGE
    timeout_seconds: int = DEFAULT_TIMEOUT_SECONDS
    base_url: str = "https://api.themoviedb.org/3"
    session: requests.Session = field(default_factory=requests.Session)

    def fetch_popular_movies(self) -> list[dict[str, Any]]:
        first_page = self._get_json(
            "/movie/popular",
            {"api_key": self.api_key, "language": self.language, "page": 1},
        )
        total_pages = first_page.get("total_pages", 1)
        movies = self._extract_movies_from_page(first_page)

        for page in range(2, total_pages + 1):
            page_payload = self._get_json(
                "/movie/popular",
                {"api_key": self.api_key, "language": self.language, "page": page},
            )
            movies.extend(self._extract_movies_from_page(page_payload))

        return movies

    def _extract_movies_from_page(self, payload: dict[str, Any]) -> list[dict[str, Any]]:
        movies: list[dict[str, Any]] = []
        for movie in payload.get("results", []):
            details = self._get_json(
                f"/movie/{movie['id']}",
                {
                    "api_key": self.api_key,
                    "language": self.language,
                    "append_to_response": "credits",
                },
            )
            credits = details.get("credits", {})
            director = next(
                (
                    crew_member["name"]
                    for crew_member in credits.get("crew", [])
                    if crew_member.get("job") == "Director"
                ),
                None,
            )
            genre_names = ", ".join(
                genre["name"] for genre in details.get("genres", []) if genre.get("name")
            )
            poster_path = movie.get("poster_path") or details.get("poster_path") or ""
            movies.append(
                {
                    "tmdb_id": movie["id"],
                    "title": movie.get("title", ""),
                    "overview": movie.get("overview", ""),
                    "release_date": movie.get("release_date") or "1970-01-01",
                    "genre": genre_names,
                    "director": director,
                    "poster_url": f"https://image.tmdb.org/t/p/w500{poster_path}" if poster_path else "",
                }
            )
        return movies

    def _get_json(self, endpoint: str, params: dict[str, Any]) -> dict[str, Any]:
        try:
            response = self.session.get(
                f"{self.base_url}{endpoint}",
                params=params,
                timeout=self.timeout_seconds,
            )
            response.raise_for_status()
        except requests.RequestException as exc:
            raise TMDBClientError(str(exc)) from exc
        return response.json()


def get_tmdb_api_key() -> str:
    return os.getenv("TMDB_API_KEY", "").strip()
