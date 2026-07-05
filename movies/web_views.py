from __future__ import annotations

from django.contrib import messages
from django.contrib.auth import login, logout
from django.contrib.auth.decorators import login_required
from django.contrib.auth.forms import AuthenticationForm
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.http import require_GET, require_http_methods

from .forms import SignUpForm, UserProfileForm
from .models import Movie
from .selectors import search_movies
from .services.catalog import list_featured_movies
from .services.profiles import get_or_create_profile
from .services.recommendations import recommend_movies_for_user


@require_http_methods(["GET", "POST"])
def signup(request):
    if request.user.is_authenticated:
        return redirect("home")

    form = SignUpForm(request.POST or None)
    if request.method == "POST" and form.is_valid():
        user = form.save()
        login(request, user)
        messages.success(request, "Tu cuenta fue creada correctamente.")
        return redirect("home")

    return render(request, "signup.html", {"form": form})


@login_required
@require_http_methods(["GET", "POST"])
def profile(request):
    user_profile = get_or_create_profile(request.user)
    form = UserProfileForm(request.POST or None, instance=user_profile)
    if request.method == "POST" and form.is_valid():
        form.save()
        messages.success(request, "Tu perfil fue actualizado.")
        return redirect("profile")

    return render(request, "profile.html", {"form": form})


@require_GET
def home(request):
    if request.user.is_authenticated:
        recommended_movies = recommend_movies_for_user(request.user)
    else:
        recommended_movies = list_featured_movies()
    return render(request, "home.html", {"movies": recommended_movies})


@require_GET
def search(request):
    query = request.GET.get("q", "")
    movies = search_movies(query)
    return render(request, "search.html", {"movies": movies, "query": query})


@require_http_methods(["GET", "POST"])
def login_view(request):
    if request.user.is_authenticated:
        return redirect("home")

    form = AuthenticationForm(request, data=request.POST or None)
    if request.method == "POST":
        if form.is_valid():
            login(request, form.get_user())
            messages.success(request, f"Bienvenido, {form.get_user().username}!")
            return redirect("home")
        messages.error(request, "Usuario o contrasena incorrectos.")

    return render(request, "login.html", {"form": form})


@require_GET
def logout_view(request):
    logout(request)
    messages.success(request, "Has cerrado sesion correctamente.")
    return redirect("home")


@require_GET
def movie_detail(request, movie_id: int):
    movie = get_object_or_404(Movie, id=movie_id)
    return render(request, "movie_detail.html", {"movie": movie})
