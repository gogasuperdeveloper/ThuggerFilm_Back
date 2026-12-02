from decimal import Decimal

import pytest

from catalog.models import Hall, Session
from movies.models import Movie

SESSIONS_URL = "/api/sessions/"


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
def hall(db):
    return Hall.objects.create(name="Hall 1", rows=5, seats_per_row=10)


@pytest.fixture
def session(movie, hall):
    return Session.objects.create(
        movie=movie,
        hall=hall,
        starts_at="2026-12-20T18:00:00Z",
        price=Decimal("150.00"),
    )


@pytest.fixture
def session_payload(movie, hall):
    return {
        "movie": movie.id,
        "hall": hall.id,
        "starts_at": "2026-12-21T20:00:00Z",
        "price": "200.00",
    }


def test_session_list(api_client, session):
    response = api_client.get(SESSIONS_URL)
    assert response.status_code == 200
    assert len(response.data) == 1


def test_create_session_without_token(api_client, session_payload):
    response = api_client.post(SESSIONS_URL, session_payload, format="json")
    assert response.status_code == 401


def test_create_session_by_user(auth_client, session_payload):
    response = auth_client.post(SESSIONS_URL, session_payload, format="json")
    assert response.status_code == 403
    assert Session.objects.count() == 0


def test_create_session_by_admin(staff_client, session_payload):
    response = staff_client.post(SESSIONS_URL, session_payload, format="json")
    assert response.status_code == 201
    assert Session.objects.count() == 1


def test_session_not_found(api_client, db):
    response = api_client.get(f"{SESSIONS_URL}999/")
    assert response.status_code == 404
