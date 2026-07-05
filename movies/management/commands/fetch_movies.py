from django.core.management.base import BaseCommand, CommandError

from movies.models import Movie
from movies.services.tmdb import SAMPLE_MOVIES, TMDBClient, TMDBClientError, get_tmdb_api_key

class Command(BaseCommand):
    help = "Fetch movies from TMDB and save them to the database"

    def handle(self, *args, **kwargs):
        api_key = get_tmdb_api_key()
        if not api_key:
            self._persist_movies(SAMPLE_MOVIES)
            self.stdout.write(self.style.SUCCESS("Películas de ejemplo cargadas"))
            return

        try:
            movies = TMDBClient(api_key=api_key).fetch_popular_movies()
        except TMDBClientError as exc:
            raise CommandError(f"No fue posible obtener peliculas desde TMDB: {exc}") from exc

        self._persist_movies(movies)
        self.stdout.write(self.style.SUCCESS("Películas actualizadas correctamente"))

    def _persist_movies(self, movies: list[dict[str, object]]) -> None:
        for movie_data in movies:
            Movie.objects.update_or_create(
                tmdb_id=movie_data["tmdb_id"],
                defaults={
                    "title": movie_data["title"],
                    "overview": movie_data["overview"],
                    "release_date": movie_data["release_date"],
                    "genre": movie_data["genre"],
                    "director": movie_data.get("director"),
                    "poster_url": movie_data["poster_url"],
                },
            )
