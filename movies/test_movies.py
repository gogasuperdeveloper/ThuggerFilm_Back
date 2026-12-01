import pytest

from .models import Genre, Movie

MOVIES_URL = "/api/movies/"


@pytest.fixture
def movie(db):
    return Movie.objects.create(
        title="Test movie",
        description="Description",
        duration=120,
        release_date="2026-01-01",
        poster_url="https://example.com/poster.jpg",
    )


@pytest.fixture
def genre(db):
    return Genre.objects.create(name="Drama")


@pytest.fixture
def movie_payload(genre):
    return {
        "title": "New movie",
        "description": "Description",
        "duration": 100,
        "release_date": "2026-02-01",
        "poster_url": "https://example.com/new.jpg",
        "genres": [genre.id],
    }


def test_movie_list(api_client, movie):
    response = api_client.get(MOVIES_URL)
    assert response.status_code == 200
    assert len(response.data) == 1


def test_movie_detail(api_client, movie):
    response = api_client.get(f"{MOVIES_URL}{movie.id}/")
    assert response.status_code == 200
    assert response.data["title"] == "Test movie"


def test_create_movie_without_token(api_client, movie_payload):
    response = api_client.post(MOVIES_URL, movie_payload, format="json")
    assert response.status_code == 401


def test_create_movie_by_user(auth_client, movie_payload):
    response = auth_client.post(MOVIES_URL, movie_payload, format="json")
    assert response.status_code == 403
    assert Movie.objects.count() == 0


def test_create_movie_by_admin(staff_client, movie_payload, genre):
    response = staff_client.post(MOVIES_URL, movie_payload, format="json")
    assert response.status_code == 201
    created = Movie.objects.get(title="New movie")
    assert list(created.genres.all()) == [genre]


def test_movie_not_found(api_client, db):
    response = api_client.get(f"{MOVIES_URL}999/")
    assert response.status_code == 404
