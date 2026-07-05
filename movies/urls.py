from django.urls import path
from .api_views import MovieListAPIView
from .web_views import home, login_view, logout_view, movie_detail, profile, search, signup

urlpatterns = [
    path("", home, name="home"),
    path("movie/<int:movie_id>/", movie_detail, name="movie_detail"),
    path("search/", search, name="search"),
    path("signup/", signup, name="signup"),
    path("login/", login_view, name="login"),
    path("logout/", logout_view, name="logout"),
    path("profile/", profile, name="profile"),
    path("api/movies/", MovieListAPIView.as_view(), name="movie-list-api"),
]
