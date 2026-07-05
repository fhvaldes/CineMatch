from unittest.mock import patch

from django.contrib.auth import get_user_model
from django.core.management import call_command
from django.core.management.base import CommandError
from django.test import TestCase
from django.urls import reverse

from .forms import UserProfileForm
from .models import Movie, UserProfile
from .services.tmdb import TMDBClientError

User = get_user_model()


class MovieModelTest(TestCase):
    def setUp(self):
        self.movie = Movie.objects.create(
            title="The Shawshank Redemption",
            overview="Two imprisoned",
            release_date="1994-09-23",
            genre="Drama, Crime",
            director="Frank Darabont",
            poster_url="https://image.tmdb.org/t/p/w500/9O7gLzmreU0nGkIB6K3BsJbzvNv.jpg",
            tmdb_id=278,
        )

    def test_movie_string_representation(self):
        self.assertEqual(str(self.movie), self.movie.title)

    def test_movie_genres_property_splits_csv_values(self):
        self.assertEqual(self.movie.genres, ["Drama", "Crime"])


class UserProfileSignalTest(TestCase):
    def test_profile_is_created_when_user_is_created(self):
        user = User.objects.create_user(username="cinefan", password="secret12345")
        self.assertTrue(UserProfile.objects.filter(user=user).exists())


class UserProfileFormTest(TestCase):
    def setUp(self):
        Movie.objects.create(
            title="Arrival",
            overview="First contact drama",
            release_date="2016-11-11",
            genre="Science Fiction, Drama",
            director="Denis Villeneuve",
            poster_url="https://example.com/arrival.jpg",
            tmdb_id=11,
        )

    def test_preferred_genre_choices_are_built_from_catalog(self):
        form = UserProfileForm()
        available_choices = dict(form.fields["preferred_genre"].choices)
        self.assertIn("Science Fiction", available_choices)
        self.assertIn("Drama", available_choices)


class WebViewsTest(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(username="ana", password="secret12345")
        self.scifi_movie = Movie.objects.create(
            title="Interstellar",
            overview="Space travel",
            release_date="2014-11-07",
            genre="Science Fiction",
            director="Christopher Nolan",
            poster_url="https://example.com/interstellar.jpg",
            tmdb_id=101,
        )
        self.drama_movie = Movie.objects.create(
            title="The Social Network",
            overview="Startup drama",
            release_date="2010-10-01",
            genre="Drama",
            director="David Fincher",
            poster_url="https://example.com/social-network.jpg",
            tmdb_id=102,
        )

    def test_home_page_loads_for_anonymous_users(self):
        response = self.client.get(reverse("home"))
        self.assertEqual(response.status_code, 200)
        self.assertIn("movies", response.context)

    def test_home_page_uses_preferred_genre_for_authenticated_users(self):
        profile = UserProfile.objects.get(user=self.user)
        profile.preferred_genre = "Science Fiction"
        profile.save()
        self.client.login(username="ana", password="secret12345")

        response = self.client.get(reverse("home"))

        self.assertEqual(response.status_code, 200)
        self.assertTrue(response.context["movies"])
        self.assertEqual(response.context["movies"][0].id, self.scifi_movie.id)

    def test_search_trims_query_and_returns_matches(self):
        response = self.client.get(reverse("search"), {"q": "  inter  "})
        self.assertContains(response, "Interstellar")
        self.assertNotContains(response, "The Social Network")

    def test_profile_requires_authentication(self):
        response = self.client.get(reverse("profile"))
        self.assertEqual(response.status_code, 302)
        self.assertIn(reverse("login"), response.url)

    def test_profile_can_be_updated(self):
        self.client.login(username="ana", password="secret12345")
        profile = UserProfile.objects.get(user=self.user)

        response = self.client.post(
            reverse("profile"),
            {
                "favorite_movies": [self.scifi_movie.id],
                "preferred_genre": "Science Fiction",
            },
            follow=True,
        )

        profile.refresh_from_db()
        self.assertEqual(response.status_code, 200)
        self.assertEqual(profile.preferred_genre, "Science Fiction")
        self.assertEqual(profile.favorite_movies.count(), 1)

    def test_signup_creates_user_and_redirects_home(self):
        response = self.client.post(
            reverse("signup"),
            {
                "username": "newuser",
                "email": "newuser@example.com",
                "password1": "MyComplexPass123",
                "password2": "MyComplexPass123",
            },
        )

        self.assertEqual(response.status_code, 302)
        self.assertTrue(User.objects.filter(username="newuser").exists())


class ApiViewTest(TestCase):
    def test_movie_list_api_returns_catalog(self):
        Movie.objects.create(
            title="Blade Runner",
            overview="Neo noir science fiction",
            release_date="1982-06-25",
            genre="Science Fiction, Thriller",
            director="Ridley Scott",
            poster_url="https://example.com/blade-runner.jpg",
            tmdb_id=201,
        )

        response = self.client.get(reverse("movie-list-api"))

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json()[0]["title"], "Blade Runner")
        self.assertEqual(response.json()[0]["genres"], ["Science Fiction", "Thriller"])


class FetchMoviesCommandTest(TestCase):
    @patch("movies.management.commands.fetch_movies.get_tmdb_api_key", return_value="")
    def test_command_loads_sample_movies_without_api_key(self, _mock_get_tmdb_api_key):
        call_command("fetch_movies")
        self.assertGreaterEqual(Movie.objects.count(), 6)

    @patch("movies.management.commands.fetch_movies.TMDBClient.fetch_popular_movies")
    @patch("movies.management.commands.fetch_movies.get_tmdb_api_key", return_value="token")
    def test_command_persists_movies_from_tmdb_client(
        self,
        _mock_get_tmdb_api_key,
        mock_fetch_popular_movies,
    ):
        mock_fetch_popular_movies.return_value = [
            {
                "tmdb_id": 999,
                "title": "The Matrix",
                "overview": "Machines and rebellion",
                "release_date": "1999-03-31",
                "genre": "Science Fiction",
                "director": "The Wachowskis",
                "poster_url": "https://example.com/matrix.jpg",
            }
        ]

        call_command("fetch_movies")

        self.assertTrue(Movie.objects.filter(tmdb_id=999, title="The Matrix").exists())

    @patch("movies.management.commands.fetch_movies.TMDBClient.fetch_popular_movies")
    @patch("movies.management.commands.fetch_movies.get_tmdb_api_key", return_value="token")
    def test_command_raises_error_when_tmdb_fails(
        self,
        _mock_get_tmdb_api_key,
        mock_fetch_popular_movies,
    ):
        mock_fetch_popular_movies.side_effect = TMDBClientError("boom")

        with self.assertRaises(CommandError):
            call_command("fetch_movies")
