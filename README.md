# 🎬 CineMatch

[![Django CI](https://github.com/fhvaldes/CineMatch/actions/workflows/django.yml/badge.svg)](https://github.com/fhvaldes/CineMatch/actions/workflows/django.yml)
[![Python](https://img.shields.io/badge/Python-3.12%20%7C%203.13-3776AB?logo=python&logoColor=white)](https://www.python.org/)
[![Django](https://img.shields.io/badge/Django-6.0-092E20?logo=django&logoColor=white)](https://www.djangoproject.com/)
[![DRF](https://img.shields.io/badge/DRF-3.17-ff1709?logo=django&logoColor=white)](https://www.django-rest-framework.org/)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)
[![uv](https://img.shields.io/badge/pkg%20manager-uv-5C2D91?logo=uv&logoColor=white)](https://github.com/astral-sh/uv)

> A Django movie-recommendation platform that helps users discover films based on
> genre preferences and a personalised profile, with a read-only REST API for
> programmatic access.

CineMatch integrates the [TMDB](https://www.themoviedb.org/) catalogue through a
dedicated service, applies recommendation logic in pure functions, and serves
both HTML and JSON from the **same business layer**.

---

## ✨ Features

- 🔐 Sign up, log in, log out (Django auth)
- 👤 User profile with favourite movies and preferred genres
- 🎞️ Movie search, movie detail, and home feed of recommendations
- 🌐 Read-only **REST API** for the catalogue (DRF)
- 🛡️ Server-rendered views (`web_views.py`) and API views (`api_views.py`) share
  the same service layer
- 🧪 Test suite with `coverage` (CI on Python 3.12 / 3.13)

---

## 🛠️ Tech Stack

| Layer | Technology |
|---|---|
| Language | Python 3.12 / 3.13 |
| Web framework | Django 6.0 |
| API | Django REST Framework 3.17 |
| External data | TMDB API + local fallback catalogue |
| Database | SQLite (dev) / PostgreSQL (prod-ready) |
| CI | GitHub Actions (matrix Python 3.12/3.13 + coverage) |
| Dependency mgmt | [`uv`](https://github.com/astral-sh/uv) (also `pip`-compatible) |

---

## 🏗️ Architecture

The codebase follows a **layered / clean-architecture** split:

```text
CineMatch/
├── manage.py
├── requirements.txt
├── pyproject.toml            # uv-managed
├── CineMatch/                # Django project (settings, urls, asgi, wsgi)
└── movies/                   # Single Django app
    ├── models.py
    ├── forms.py
    ├── signals.py
    ├── selectors.py          # READ queries (no side effects)
    ├── services/             # WRITE / business logic
    │   ├── catalog.py
    │   ├── profiles.py
    │   ├── recommendations.py
    │   └── tmdb.py
    ├── web_views.py          # HTML views
    ├── api_views.py          # DRF views
    ├── tests.py
    └── management/commands/fetch_movies.py
```

- **`selectors.py`** — pure read queries, used by both views and services.
- **`services/`** — encapsulates business rules, third-party API calls (TMDB),
  and write operations.
- **`web_views.py` / `api_views.py`** — thin HTTP/DRF adapters; they call
  services and selectors, never touch the DB or external APIs directly.

---

## 🚀 Installation

```bash
git clone https://github.com/fhvaldes/CineMatch.git
cd CineMatch
```

### Option A — `uv` (recommended)

```bash
uv venv
uv pip install -r requirements.txt
uv run python manage.py migrate
uv run python manage.py createsuperuser
uv run python manage.py fetch_movies   # TMDB catalogue + fallback
uv run python manage.py runserver
```

### Option B — `pip` / `venv`

```bash
python -m venv .venv
source .venv/bin/activate          # Windows: .venv\Scripts\activate
pip install -r requirements.txt
python manage.py migrate
python manage.py createsuperuser
python manage.py fetch_movies
python manage.py runserver
```

Visit <http://127.0.0.1:8000/>.

---

## 🔑 Environment variables

Create a `.env` file (or export them in your shell) before running:

```dotenv
DJANGO_SECRET_KEY=replace-me
DJANGO_DEBUG=true
DJANGO_ALLOWED_HOSTS=localhost,127.0.0.1
TMDB_API_KEY=                        # optional — falls back to a sample catalogue
```

> Never commit your real `DJANGO_SECRET_KEY` or `TMDB_API_KEY`.

---

## 🧪 Tests

```bash
# With uv
uv run coverage run manage.py test
uv run coverage report

# With pip
coverage run manage.py test
coverage report
```

CI runs the same flow on Python 3.12 and 3.13 in
[`.github/workflows/django.yml`](.github/workflows/django.yml).

---

## 🌐 API endpoints

| Method | Path | Description |
|---|---|---|
| `GET` | `/movies/api/movies/` | List all movies in the catalogue |
| `GET` | `/movies/api/movies/<id>/` | Retrieve a single movie |
| `POST` | `/accounts/signup/` | Create a user account |
| `GET` / `POST` | `/accounts/login/` | Authenticate |

---

## 📦 Project status

Actively maintained as a reference implementation of a layered Django backend.
Open to PRs and suggestions — please open an issue first for non-trivial
changes.

---

## 📄 License

Released under the [MIT License](LICENSE).
