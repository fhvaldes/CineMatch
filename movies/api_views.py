from rest_framework import generics

from .selectors import list_api_movies
from .serializers import MovieSerializer


class MovieListAPIView(generics.ListAPIView):
    serializer_class = MovieSerializer

    def get_queryset(self):
        return list_api_movies()
