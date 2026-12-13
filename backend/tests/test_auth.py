def test_register_user_successfully(client):
    response = client.post(
        "/api/auth/register",
        json={
            "full_name": "Test User",
            "email": "testuser@example.com",
            "password": "StrongPassword123!"
        }
    )

    assert response.status_code == 201
    assert response.json()["email"] == "testuser@example.com"
    assert response.json()["role"] == "customer"
    assert "hashed_password" not in response.json()


def test_register_user_with_duplicate_email(client):
    payload = {
        "full_name": "Duplicate User",
        "email": "duplicate@example.com",
        "password": "StrongPassword123!"
    }

    first_response = client.post("/api/auth/register", json=payload)
    second_response = client.post("/api/auth/register", json=payload)

    assert first_response.status_code == 201
    assert second_response.status_code == 409