from django.contrib import admin

from .models import Movie, UserProfile

admin.site.register(UserProfile)
admin.site.register(Movie)
