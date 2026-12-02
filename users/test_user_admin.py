USERS_URL = "/api/auth/users/"


def test_users_list_without_token(api_client):
    response = api_client.get(USERS_URL)
    assert response.status_code == 401


def test_users_list_by_regular_user(auth_client):
    response = auth_client.get(USERS_URL)
    assert response.status_code == 403


def test_users_list_by_staff(staff_client, user):
    response = staff_client.get(USERS_URL)
    assert response.status_code == 200
    assert len(response.data) == 2
