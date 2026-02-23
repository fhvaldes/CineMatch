from django.core.management.base import BaseCommand
import os
import requests
from movies.models import Movie

class Command(BaseCommand):
    """
    Django management command to fetch popular movies from TMDB and save them to the database.
    """
    help = "Fetch movies from TMDB and save them to the database"

    def handle(self, *args, **kwargs):
        """
        Main method to handle the fetching and saving of movies.
        """
        api_key = os.getenv("TMDB_API_KEY")
        if not api_key:
            sample_movies = [
                {
                    "tmdb_id": 900001,
                    "title": "Inception",
                    "overview": "Un ladrón especializado en extraer secretos del subconsciente es reclutado para implantar una idea.",
                    "release_date": "2010-07-16",
                    "genre": "Ciencia ficción",
                    "director": "Christopher Nolan",
                    "poster_url": "https://image.tmdb.org/t/p/w500/edv5CZvWj09upOsy2Y6IwDhK8bt.jpg",
                },
                {
                    "tmdb_id": 900002,
                    "title": "Interstellar",
                    "overview": "Un equipo de exploradores viaja a través de un agujero de gusano en busca del futuro de la humanidad.",
                    "release_date": "2014-11-07",
                    "genre": "Ciencia ficción",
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
                    "overview": "Un pianista de jazz y una aspirante a actriz viven un romance mientras persiguen sus sueños.",
                    "release_date": "2016-12-09",
                    "genre": "Romance",
                    "director": "Damien Chazelle",
                    "poster_url": "https://image.tmdb.org/t/p/w500/uDO8zWDhfWwoFdKS4fzkUJt0Rf0.jpg",
                },
                {
                    "tmdb_id": 900005,
                    "title": "Mad Max: Fury Road",
                    "overview": "En un páramo postapocalíptico, Max se une a Furiosa para escapar de un tirano.",
                    "release_date": "2015-05-15",
                    "genre": "Acción",
                    "director": "George Miller",
                    "poster_url": "https://image.tmdb.org/t/p/w500/8tZYtuWezp8JbcsvHYO0O46tFbo.jpg",
                },
                {
                    "tmdb_id": 900006,
                    "title": "Coco",
                    "overview": "Un niño apasionado por la música viaja a la Tierra de los Muertos para descubrir su herencia familiar.",
                    "release_date": "2017-11-22",
                    "genre": "Animación",
                    "director": "Lee Unkrich",
                    "poster_url": "https://image.tmdb.org/t/p/w500/gGEsBPAijhVUFoiNpgZXqRVWJt2.jpg",
                },
            ]
            for movie_data in sample_movies:
                Movie.objects.update_or_create(
                    tmdb_id=movie_data["tmdb_id"],
                    defaults={
                        "title": movie_data["title"],
                        "overview": movie_data["overview"],
                        "release_date": movie_data["release_date"],
                        "genre": movie_data["genre"],
                        "director": movie_data["director"],
                        "poster_url": movie_data["poster_url"],
                    },
                )
            self.stdout.write(self.style.SUCCESS("Películas de ejemplo cargadas"))
            return

        base_url = "https://api.themoviedb.org/3"
        endpoint = "/movie/popular"
        params = {
            "api_key": api_key,
            "language": "es-ES",
            "page": 1,
        }

        response = requests.get(base_url + endpoint, params=params).json()
        total_pages = response.get("total_pages", 1)

        for page in range(1, total_pages + 1):
            params["page"] = page
            response = requests.get(base_url + endpoint, params=params).json()

            for movie_data in response.get("results", []):
                details_url = f"{base_url}/movie/{movie_data['id']}"
                details_params = {"api_key": api_key, "language": "es-ES"}
                details_response = requests.get(details_url, params=details_params).json()

                credits_url = f"{base_url}/movie/{movie_data['id']}/credits"
                credits_response = requests.get(credits_url, params={"api_key": api_key}).json()
                director = next(
                    (crew["name"] for crew in credits_response.get("crew", []) if crew["job"] == "Director"),
                    None,
                )

                Movie.objects.update_or_create(
                    tmdb_id=movie_data["id"],
                    defaults={
                        "title": movie_data["title"],
                        "overview": movie_data["overview"],
                        "release_date": movie_data["release_date"],
                        "genre": ", ".join(
                            [genre["name"] for genre in details_response.get("genres", [])]
                        ),
                        "director": director,
                        "poster_url": f"https://image.tmdb.org/t/p/w500{movie_data['poster_path']}",
                    },
                )

            self.stdout.write(self.style.SUCCESS(f"Página {page} de {total_pages} procesada"))

        self.stdout.write(self.style.SUCCESS("Películas actualizadas correctamente"))
