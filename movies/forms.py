from django import forms
from django.contrib.auth.forms import UserCreationForm
from django.contrib.auth.models import User
from django.db.utils import OperationalError, ProgrammingError
from .models import UserProfile, Movie


class SignUpForm(UserCreationForm):
    """
    A form for creating new users. Inherits from Django's UserCreationForm.
    """
    class Meta:
        """
        Meta class to specify the model and fields to be used in the form.
        """
        model = User
        fields = ["username", "email", "password1", "password2"]


class UserProfileForm(forms.ModelForm):
    """
    A form for updating user profiles. Inherits from Django's ModelForm.
    """
    preferred_genre = forms.ChoiceField(choices=[], required=False)

    def __init__(self, *args, **kwargs):
        """
        Initialize the form and populate genre choices.
        """
        super().__init__(*args, **kwargs)
        try:
            genres = Movie.objects.values_list("genre", flat=True).distinct()
            self.fields["preferred_genre"].choices = [(genre, genre) for genre in genres if genre]
        except (OperationalError, ProgrammingError):
            self.fields["preferred_genre"].choices = []

    class Meta:
        """
        Meta class to specify the model and fields to be used in the form.
        """
        model = UserProfile
        fields = ["favorite_movies", "preferred_genre"]
