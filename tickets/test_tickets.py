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
        starts_at="2026-12-21T20:00:00Z",
        price=Decimal("200.00"),
    )


@pytest.fixture
def booking(user, session):
    return Booking.objects.create(user=user, session=session, row=1, seat=1)


@pytest.fixture
def pay_payload():
    return {
        "card_number": "4111111111111111",
        "expiry_month": 12,
        "expiry_year": 2030,
    }


def test_pay_booking(auth_client, booking, card, pay_payload):
    response = auth_client.post(f"/api/bookings/{booking.id}/pay/", pay_payload)
    assert response.status_code == 200
    booking.refresh_from_db()
    card.refresh_from_db()
    assert booking.is_paid is True
    assert booking.card == card
    assert len(booking.ticket_code) == 36
    assert card.balance == Decimal("800.00")
    assert response.data["ticket_code"] == booking.ticket_code


def test_pay_booking_insufficient_funds(auth_client, booking, card, pay_payload):
    booking.session.price = Decimal("5000.00")
    booking.session.save()
    response = auth_client.post(f"/api/bookings/{booking.id}/pay/", pay_payload)
    assert response.status_code == 400
    booking.refresh_from_db()
    card.refresh_from_db()
    assert booking.is_paid is False
    assert booking.ticket_code == ""
    assert card.balance == Decimal("1000.00")


def test_pay_booking_twice(auth_client, booking, card, pay_payload):
    auth_client.post(f"/api/bookings/{booking.id}/pay/", pay_payload)
    response = auth_client.post(f"/api/bookings/{booking.id}/pay/", pay_payload)
    assert response.status_code == 400
    card.refresh_from_db()
    assert card.balance == Decimal("800.00")


def test_pay_someone_elses_booking(auth_client, session, card, pay_payload):
    other = User.objects.create_user(username="other", password="OtherPass123")
    booking = Booking.objects.create(user=other, session=session, row=2, seat=2)
    response = auth_client.post(f"/api/bookings/{booking.id}/pay/", pay_payload)
    assert response.status_code == 404
    booking.refresh_from_db()
    assert booking.is_paid is False


def test_pay_without_token(api_client, booking, pay_payload):
    response = api_client.post(f"/api/bookings/{booking.id}/pay/", pay_payload)
    assert response.status_code == 401


def test_my_bookings_only_own(auth_client, booking, session):
    other = User.objects.create_user(username="other", password="OtherPass123")
    Booking.objects.create(user=other, session=session, row=3, seat=3)
    response = auth_client.get("/api/bookings/my/")
    assert response.status_code == 200
    assert len(response.data) == 1
    assert response.data[0]["id"] == booking.id


def test_my_bookings_without_token(api_client):
    response = api_client.get("/api/bookings/my/")
    assert response.status_code == 401


def test_my_bookings_returns_ticket_fields(auth_client, booking, card, pay_payload):
    auth_client.post(f"/api/bookings/{booking.id}/pay/", pay_payload)
    response = auth_client.get("/api/bookings/my/")
    assert response.status_code == 200
    ticket = response.data[0]
    for field in (
        "id",
        "session",
        "row",
        "seat",
        "is_paid",
        "ticket_code",
        "is_used",
    ):
        assert field in ticket
    assert len(ticket["ticket_code"]) == 36
    assert ticket["is_used"] is False
