from rest_framework import serializers
from .models import Movie


class MovieSerializer(serializers.ModelSerializer):
    genres = serializers.ListField(child=serializers.CharField(), read_only=True)

    class Meta:
        model = Movie
        fields = [
            "id",
            "title",
            "overview",
            "release_date",
            "genre",
            "genres",
            "director",
            "poster_url",
            "tmdb_id",
        ]
