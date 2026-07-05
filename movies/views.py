from .api_views import MovieListAPIView
from .web_views import (
    home,
    login_view,
    logout_view,
    movie_detail,
    profile,
    search,
    signup,
)

__all__ = [
    "MovieListAPIView",
    "home",
    "login_view",
    "logout_view",
    "movie_detail",
    "profile",
    "search",
    "signup",
]
