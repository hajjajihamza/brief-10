
def test_protected_route_without_token(client):
    response = client.get("/users/me")

    assert response.status_code == 401


def test_protected_route_with_token(client, test_user):
    # Login
    login_response = client.post(
        "/auth/login",
        json={
            "email": "test@finbank.ma",
            "password": "password123",
        },
    )

    access_token = login_response.json()["access_token"]

    # Access protected route
    response = client.get(
        "/auth/me",
        headers={
            "Authorization": f"Bearer {access_token}"
        },
    )

    print(response.json())

    assert response.status_code == 200
