from decimal import Decimal

from payments.models import Card

CHARGE_URL = "/api/payments/charge/"

PAYLOAD = {
    "card_number": "4111111111111111",
    "expiry_month": 12,
    "expiry_year": 2030,
    "amount": "250.00",
}


def test_charge_success(auth_client, card):
    response = auth_client.post(CHARGE_URL, PAYLOAD, format="json")
    assert response.status_code == 200
    assert response.data["balance"] == Decimal("750.00")
    card.refresh_from_db()
    assert card.balance == Decimal("750.00")


def test_charge_invalid_luhn_number(auth_client, card):
    payload = {**PAYLOAD, "card_number": "4111111111111112"}
    response = auth_client.post(CHARGE_URL, payload, format="json")
    assert response.status_code == 400


def test_charge_card_not_found(auth_client):
    payload = {**PAYLOAD, "card_number": "4242424242424242"}
    response = auth_client.post(CHARGE_URL, payload, format="json")
    assert response.status_code == 400


def test_charge_insufficient_funds(auth_client, card):
    payload = {**PAYLOAD, "amount": "5000.00"}
    response = auth_client.post(CHARGE_URL, payload, format="json")
    assert response.status_code == 400
    card.refresh_from_db()
    assert card.balance == Decimal("1000.00")


def test_charge_expired_card(auth_client):
    Card.objects.create(
        number="5555555555554444",
        holder="George",
        expiry_month=1,
        expiry_year=2020,
        balance=Decimal("1000.00"),
    )
    payload = {
        **PAYLOAD,
        "card_number": "5555555555554444",
        "expiry_month": 1,
        "expiry_year": 2020,
    }
    response = auth_client.post(CHARGE_URL, payload, format="json")
    assert response.status_code == 400


def test_charge_without_token(api_client):
    response = api_client.post(CHARGE_URL, PAYLOAD, format="json")
    assert response.status_code == 401
