import pytest

from bookings.models import Booking
from catalog.models import Hall, Session
from movies.models import Movie

BOOKINGS_URL = "/api/bookings/"


@pytest.fixture
def session(db):
    movie = Movie.objects.create(
        title="Test movie",
        description="Description",
        duration=120,
        release_date="2026-01-01",
        poster_url="https://example.com/poster.jpg",
    )
    hall = Hall.objects.create(name="Hall 1", rows=5, seats_per_row=10)
    return Session.objects.create(
        movie=movie,
        hall=hall,
        starts_at="2030-01-01T18:00:00Z",
        price="150.00",
    )


def test_create_booking_success(auth_client, user, session):
    payload = {"session": session.id, "row": 2, "seat": 3}
    response = auth_client.post(BOOKINGS_URL, payload, format="json")
    assert response.status_code == 201
    booking = Booking.objects.get(session=session, row=2, seat=3)
    assert booking.user == user
    assert booking.is_paid is False


def test_create_booking_seat_taken(auth_client, user, session):
    Booking.objects.create(user=user, session=session, row=2, seat=3)
    payload = {"session": session.id, "row": 2, "seat": 3}
    response = auth_client.post(BOOKINGS_URL, payload, format="json")
    assert response.status_code == 400
    assert Booking.objects.count() == 1


def test_create_booking_seat_outside_hall(auth_client, session):
    payload = {"session": session.id, "row": 6, "seat": 1}
    response = auth_client.post(BOOKINGS_URL, payload, format="json")
    assert response.status_code == 400
    assert Booking.objects.count() == 0


def test_create_booking_session_not_found(auth_client):
    payload = {"session": 9999, "row": 1, "seat": 1}
    response = auth_client.post(BOOKINGS_URL, payload, format="json")
    assert response.status_code == 404


def test_create_booking_without_token(api_client, session):
    payload = {"session": session.id, "row": 2, "seat": 3}
    response = api_client.post(BOOKINGS_URL, payload, format="json")
    assert response.status_code == 401


def test_session_seats_returns_taken(api_client, user, session):
    Booking.objects.create(user=user, session=session, row=2, seat=3)
    response = api_client.get(f"/api/sessions/{session.id}/seats/")
    assert response.status_code == 200
    assert response.data["rows"] == 5
    assert response.data["seats_per_row"] == 10
    assert response.data["taken"] == [{"row": 2, "seat": 3}]


def test_session_seats_empty(api_client, session):
    response = api_client.get(f"/api/sessions/{session.id}/seats/")
    assert response.status_code == 200
    assert response.data["taken"] == []


def test_session_seats_session_not_found(api_client):
    response = api_client.get("/api/sessions/9999/seats/")
    assert response.status_code == 404
