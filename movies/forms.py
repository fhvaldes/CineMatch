from django import forms
from django.contrib.auth.forms import UserCreationForm
from django.contrib.auth.models import User

from .models import UserProfile
from .selectors import list_distinct_genres


class SignUpForm(UserCreationForm):
    class Meta:
        model = User
        fields = ["username", "email", "password1", "password2"]


class UserProfileForm(forms.ModelForm):
    preferred_genre = forms.ChoiceField(choices=[], required=False)

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        genres = list_distinct_genres()
        self.fields["preferred_genre"].choices = [("", "Sin preferencia")] + [
            (genre, genre) for genre in genres
        ]

    class Meta:
        model = UserProfile
        fields = ["favorite_movies", "preferred_genre"]
