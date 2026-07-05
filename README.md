# CineMatch

CineMatch is a Django-based web application that allows users to sign up, log in, manage their profiles, search for movies, and get recommendations based on their preferred genre. It also includes a small read-only API for the movie catalog.

## Features

- User signup, login, and logout
- User profile view and update
- Movie recommendations based on user preferences
- Home page with recommended movies
- Movie search functionality
- Movie detail view
- API to list all movies
- TMDB ingestion command with fallback sample catalog

## Installation

1. Clone the repository:
    ```bash
    git clone https://github.com/fhvaldes/CineMatch.git
    cd CineMatch
    ```

2. Create a virtual environment and activate it:
    ```bash
    python -m venv .venv
    source .venv/bin/activate  # On Windows use `.venv\Scripts\activate`
    ```

3. Install the required packages:
    ```bash
    pip install -r requirements.txt
    ```

4. Configure environment variables:
    ```bash
    export DJANGO_SECRET_KEY="replace-me"
    export DJANGO_DEBUG="true"
    export DJANGO_ALLOWED_HOSTS="localhost,127.0.0.1"
    export TMDB_API_KEY=""
    ```

5. Apply migrations:
    ```bash
    python manage.py migrate
    ```

6. Create a superuser:
    ```bash
    python manage.py createsuperuser
    ```

7. Optionally load the movie catalog:
    ```bash
    python manage.py fetch_movies
    ```

8. Run the development server:
    ```bash
    python manage.py runserver
    ```

## Running Tests

To run the tests, use the following command:
```bash
python manage.py test
```

For a coverage report:
```bash
coverage run manage.py test
coverage report
```

## API Endpoints

- `GET /movies/api/movies/` - List all movies

## Project Structure

- `movies/` - Main application code
- `movies/selectors.py` - Read-only query helpers
- `movies/services/` - Business logic and TMDB integration
- `movies/web_views.py` - Server-rendered HTML views
- `movies/api_views.py` - DRF API views
- `templates/` - Contains the HTML templates
- `static/` - Contains static files (CSS, JavaScript, images)
- `.github/workflows/django.yml` - CI pipeline
