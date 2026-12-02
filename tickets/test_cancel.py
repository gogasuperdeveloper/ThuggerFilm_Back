from datetime import date
from decimal import Decimal

import pytest
from django.contrib.auth.models import User

from bookings.models import Booking
from catalog.models import Hall, Session
from movies.models import Movie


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
    card.balance = Decimal("800.00")
    card.save()
    return Booking.objects.create(
        user=user,
        session=session,
        row=1,
        seat=1,
        is_paid=True,
        card=card,
        ticket_code="11111111-1111-1111-1111-111111111111",
    )


def test_cancel_paid_booking_refunds_card(auth_client, paid_booking, card):
    response = auth_client.post(f"/api/bookings/{paid_booking.id}/cancel/")
    assert response.status_code == 200
    assert not Booking.objects.filter(id=paid_booking.id).exists()
    card.refresh_from_db()
    assert card.balance == Decimal("1000.00")


def test_cancel_unpaid_booking_no_refund(auth_client, user, session, card):
    booking = Booking.objects.create(user=user, session=session, row=2, seat=2)
    response = auth_client.post(f"/api/bookings/{booking.id}/cancel/")
    assert response.status_code == 200
    assert not Booking.objects.filter(id=booking.id).exists()
    seats = auth_client.get(f"/api/sessions/{session.id}/seats/")
    assert {"row": 2, "seat": 2} not in seats.data["taken"]
    card.refresh_from_db()
    assert card.balance == Decimal("1000.00")


def test_cancel_used_ticket_fails(auth_client, paid_booking, card):
    paid_booking.is_used = True
    paid_booking.save()
    response = auth_client.post(f"/api/bookings/{paid_booking.id}/cancel/")
    assert response.status_code == 400
    assert Booking.objects.filter(id=paid_booking.id).exists()
    card.refresh_from_db()
    assert card.balance == Decimal("800.00")


def test_cancel_after_session_started_fails(auth_client, paid_booking, card):
    paid_booking.session.starts_at = "2000-01-01T10:00:00Z"
    paid_booking.session.save()
    response = auth_client.post(f"/api/bookings/{paid_booking.id}/cancel/")
    assert response.status_code == 400
    assert Booking.objects.filter(id=paid_booking.id).exists()
    card.refresh_from_db()
    assert card.balance == Decimal("800.00")


def test_cancel_someone_elses_booking(auth_client, session, card):
    other = User.objects.create_user(username="other", password="OtherPass123")
    booking = Booking.objects.create(user=other, session=session, row=3, seat=3)
    response = auth_client.post(f"/api/bookings/{booking.id}/cancel/")
    assert response.status_code == 404
    assert Booking.objects.filter(id=booking.id).exists()


def test_cancel_without_token(api_client, paid_booking):
    response = api_client.post(f"/api/bookings/{paid_booking.id}/cancel/")
    assert response.status_code == 401
