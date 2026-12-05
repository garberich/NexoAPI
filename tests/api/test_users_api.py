from uuid import uuid4

from httpx import USE_CLIENT_DEFAULT


def create_user(client, username, email, role_id=None, auth=USE_CLIENT_DEFAULT):
    payload = {
        "username": username,
        "password": "secret123",
        "email": email,
        "name": "Test User",
    }
    if role_id is not None:
        payload["role_id"] = role_id
    return client.post("/user/", json=payload, auth=auth)


def test_admin_can_create_user(client, role_ids):
    username = f"created_{uuid4().hex[:8]}"
    response = create_user(
        client,
        username,
        f"{username}@mail.com",
        role_id=role_ids["OPERATOR"],
    )

    assert response.status_code == 201
    data = response.json()
    assert data["username"] == username
    assert data["role_id"] == role_ids["OPERATOR"]
    assert data["status"] == "ACTIVE"
    assert "password" not in data


def test_create_user_requires_authentication(client):
    response = create_user(client, "no_auth", "no-auth@mail.com", auth=None)
    assert response.status_code == 401


def test_non_admin_cannot_create_users(
    client, role_ids, operator_credentials, viewer_credentials
):
    operator_response = create_user(
        client,
        f"by_operator_{uuid4().hex[:8]}",
        f"by-operator-{uuid4().hex[:8]}@mail.com",
        role_id=role_ids["VIEWER"],
        auth=operator_credentials,
    )
    viewer_response = create_user(
        client,
        f"by_viewer_{uuid4().hex[:8]}",
        f"by-viewer-{uuid4().hex[:8]}@mail.com",
        role_id=role_ids["VIEWER"],
        auth=viewer_credentials,
    )

    assert operator_response.status_code == 403
    assert viewer_response.status_code == 403


def test_create_user_with_invalid_credentials(client, role_ids):
    response = create_user(
        client,
        "bad_credentials",
        "bad-credentials@mail.com",
        role_id=role_ids["VIEWER"],
        auth=("admin", "wrong-password"),
    )
    assert response.status_code == 401


def test_create_user_with_duplicate_email(client):
    email = f"duplicate-{uuid4().hex[:8]}@mail.com"
    create_user(client, f"first_{uuid4().hex[:8]}", email)
    response = create_user(client, f"second_{uuid4().hex[:8]}", email)

    assert response.status_code == 400
    assert "already exists" in response.json()["detail"]


def test_get_user(client, role_ids):
    created = create_user(
        client, f"get_{uuid4().hex[:8]}", f"get-{uuid4().hex[:8]}@mail.com", role_ids["VIEWER"]
    )
    user_id = created.json()["id"]

    response = client.get(f"/user/{user_id}")

    assert response.status_code == 200
    assert response.json()["id"] == user_id


def test_get_user_not_found(client):
    assert client.get(f"/user/{uuid4()}").status_code == 404


def test_viewer_cannot_read_users(client, role_ids, viewer_credentials):
    created = create_user(
        client, f"hidden_{uuid4().hex[:8]}", f"hidden-{uuid4().hex[:8]}@mail.com", role_ids["VIEWER"]
    )

    response = client.get(f"/user/{created.json()['id']}", auth=viewer_credentials)

    assert response.status_code == 403


def test_admin_can_update_user(client):
    created = create_user(client, f"old_{uuid4().hex[:8]}", f"old-{uuid4().hex[:8]}@mail.com")
    user_id = created.json()["id"]
    new_email = f"new-{uuid4().hex[:8]}@mail.com"

    response = client.put(
        f"/user/{user_id}",
        json={
            "username": f"new_{uuid4().hex[:8]}",
            "email": new_email,
            "name": "New Name",
        },
    )

    assert response.status_code == 200
    assert response.json()["email"] == new_email


def test_operator_cannot_update_users(client, operator_credentials):
    created = create_user(client, f"target_{uuid4().hex[:8]}", f"target-{uuid4().hex[:8]}@mail.com")

    response = client.put(
        f"/user/{created.json()['id']}",
        json={
            "username": "hacked",
            "email": "hacked@mail.com",
            "name": "Hacked",
        },
        auth=operator_credentials,
    )

    assert response.status_code == 403


def test_update_user_not_found(client):
    response = client.put(
        f"/user/{uuid4()}",
        json={
            "username": "missing",
            "email": f"missing-{uuid4().hex[:8]}@mail.com",
            "name": "Missing",
        },
    )
    assert response.status_code == 404


def test_admin_can_change_status(client):
    created = create_user(client, f"status_{uuid4().hex[:8]}", f"status-{uuid4().hex[:8]}@mail.com")
    user_id = created.json()["id"]

    response = client.patch(f"/user/{user_id}/status", json={"status": "INACTIVE"})

    assert response.status_code == 200
    assert response.json()["status"] == "INACTIVE"
    assert client.get(f"/user/{user_id}").json()["status"] == "INACTIVE"


def test_inactive_user_cannot_authenticate(client, role_ids):
    username = f"inactive_{uuid4().hex[:8]}"
    created = create_user(
        client,
        username,
        f"{username}@mail.com",
        role_id=role_ids["OPERATOR"],
    )
    user_id = created.json()["id"]
    credentials = (username, "secret123")

    client.patch(f"/user/{user_id}/status", json={"status": "INACTIVE"})

    assert client.get("/customer/", auth=credentials).status_code == 403


def test_admin_can_change_role(client, role_ids):
    created = create_user(client, f"role_{uuid4().hex[:8]}", f"role-{uuid4().hex[:8]}@mail.com")
    user_id = created.json()["id"]

    response = client.patch(
        f"/user/{user_id}/role", json={"role_id": role_ids["VIEWER"]}
    )

    assert response.status_code == 200
    assert response.json()["role_id"] == role_ids["VIEWER"]


def test_operator_cannot_change_roles(client, role_ids, operator_credentials):
    created = create_user(client, f"target_{uuid4().hex[:8]}", f"target-{uuid4().hex[:8]}@mail.com")

    response = client.patch(
        f"/user/{created.json()['id']}/role",
        json={"role_id": role_ids["ADMIN"]},
        auth=operator_credentials,
    )

    assert response.status_code == 403


def test_admin_can_change_password(client):
    created = create_user(client, f"password_{uuid4().hex[:8]}", f"password-{uuid4().hex[:8]}@mail.com")
    user_id = created.json()["id"]

    response = client.patch(
        f"/user/{user_id}/password",
        json={"current_password": "secret123", "new_password": "new-secret456"},
    )

    assert response.status_code == 200

    wrong_password = client.patch(
        f"/user/{user_id}/password",
        json={"current_password": "secret123", "new_password": "another-secret"},
    )
    assert wrong_password.status_code == 400
    assert "incorrect" in wrong_password.json()["detail"]


def test_viewer_can_read_customers_but_not_write(client, viewer_credentials):
    assert client.get("/customer/", auth=viewer_credentials).status_code == 200

    response = client.post(
        "/customer/",
        json={
            "name": "Viewer Customer",
            "email": f"viewer-customer-{uuid4().hex[:8]}@mail.com",
        },
        auth=viewer_credentials,
    )
    assert response.status_code == 403


def test_operator_can_write_customers(client, operator_credentials):
    response = client.post(
        "/customer/",
        json={
            "name": "Operator Customer",
            "email": f"operator-customer-{uuid4().hex[:8]}@mail.com",
        },
        auth=operator_credentials,
    )
    assert response.status_code == 201
