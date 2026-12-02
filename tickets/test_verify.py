from datetime import date
from decimal import Decimal

import pytest

from bookings.models import Booking
from catalog.models import Hall, Session
from movies.models import Movie

TICKET_CODE = "22222222-2222-2222-2222-222222222222"
VERIFY_URL = "/api/bookings/verify/"


@pytest.fixture
def session(db):
    movie = Movie.objects.create(
        title="Little Women",
        description="Drama",
        duration=135,
        release_date=date(2019, 12, 25),
        poster_url="https://example.com/poster.jpg",
    )
    hall = Hall.objects.create(name="Hall 1", rows=5, seats_per_row=10)
    return Session.objects.create(
        movie=movie,
        hall=hall,
        starts_at="2999-12-21T20:00:00Z",
        price=Decimal("200.00"),
    )


@pytest.fixture
def paid_booking(user, session, card):
    return Booking.objects.create(
        user=user,
        session=session,
        row=4,
        seat=7,
        is_paid=True,
        card=card,
        ticket_code=TICKET_CODE,
    )


def test_verify_valid_ticket(staff_client, paid_booking):
    response = staff_client.post(VERIFY_URL, {"ticket_code": TICKET_CODE})
    assert response.status_code == 200
    assert response.data["row"] == 4
    assert response.data["seat"] == 7
    assert response.data["session"] == paid_booking.session_id
    paid_booking.refresh_from_db()
    assert paid_booking.is_used is True


def test_verify_same_ticket_twice(staff_client, paid_booking):
    staff_client.post(VERIFY_URL, {"ticket_code": TICKET_CODE})
    response = staff_client.post(VERIFY_URL, {"ticket_code": TICKET_CODE})
    assert response.status_code == 400


def test_verify_unknown_code(staff_client, paid_booking):
    response = staff_client.post(VERIFY_URL, {"ticket_code": "unknown-code"})
    assert response.status_code == 404
    paid_booking.refresh_from_db()
    assert paid_booking.is_used is False


def test_verify_unpaid_booking_not_found(staff_client, user, session):
    Booking.objects.create(
        user=user, session=session, row=1, seat=1, ticket_code=TICKET_CODE
    )
    response = staff_client.post(VERIFY_URL, {"ticket_code": TICKET_CODE})
    assert response.status_code == 404


def test_verify_by_regular_user(auth_client, paid_booking):
    response = auth_client.post(VERIFY_URL, {"ticket_code": TICKET_CODE})
    assert response.status_code == 403
    paid_booking.refresh_from_db()
    assert paid_booking.is_used is False


def test_verify_without_token(api_client, paid_booking):
    response = api_client.post(VERIFY_URL, {"ticket_code": TICKET_CODE})
    assert response.status_code == 401
