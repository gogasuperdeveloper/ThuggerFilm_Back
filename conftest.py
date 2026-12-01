from decimal import Decimal

import pytest
from django.contrib.auth.models import User
from rest_framework.test import APIClient

from payments.models import Card


@pytest.fixture
def api_client(db):
    return APIClient()


@pytest.fixture
def user(db):
    return User.objects.create_user(
        username="george",
        email="george@example.com",
        password="StrongPass123",
    )


@pytest.fixture
def auth_client(api_client, user):
    response = api_client.post(
        "/api/auth/login/",
        {"username": "george", "password": "StrongPass123"},
        format="json",
    )
    api_client.credentials(HTTP_AUTHORIZATION=f"Bearer {response.data['access']}")
    return api_client


@pytest.fixture
def card(db):
    return Card.objects.create(
        number="4111111111111111",
        holder="George",
        expiry_month=12,
        expiry_year=2030,
        balance=Decimal("1000.00"),
    )


@pytest.fixture
def staff_user(db):
    return User.objects.create_user(
        username="staff",
        email="staff@example.com",
        password="StaffPass123",
        is_staff=True,
    )


@pytest.fixture
def staff_client(staff_user):
    client = APIClient()
    response = client.post(
        "/api/auth/login/",
        {"username": "staff", "password": "StaffPass123"},
        format="json",
    )
    client.credentials(HTTP_AUTHORIZATION=f"Bearer {response.data['access']}")
    return client
