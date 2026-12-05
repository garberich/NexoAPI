from uuid import uuid4


def create_user(client, username, role_id):
    response = client.post(
        "/user/",
        json={
            "username": username,
            "password": "secret123",
            "email": f"{username}@mail.com",
            "name": username,
            "role_id": role_id,
        },
    )
    assert response.status_code == 201
    return (username, "secret123")


def test_list_roles(client):
    response = client.get("/role/")

    assert response.status_code == 200
    names = {role["name"] for role in response.json()}
    assert {"ADMIN", "OPERATOR", "VIEWER"}.issubset(names)


def test_non_admin_cannot_manage_roles(client, operator_credentials, viewer_credentials):
    payload = {
        "name": "Forbidden",
        "description": "Should fail",
        "permissions": ["customers:read"],
    }

    assert client.post("/role/", json=payload, auth=operator_credentials).status_code == 403
    assert client.post("/role/", json=payload, auth=viewer_credentials).status_code == 403
    assert client.get("/role/", auth=viewer_credentials).status_code == 403


def test_create_get_update_and_delete_role(client):
    created = client.post(
        "/role/",
        json={
            "name": f"auditor_{uuid4().hex[:8]}",
            "description": "Only reads customers",
            "permissions": ["customers:read"],
        },
    )
    assert created.status_code == 201
    role_id = created.json()["id"]

    fetched = client.get(f"/role/{role_id}")
    assert fetched.status_code == 200
    assert fetched.json()["permissions"] == ["customers:read"]

    updated = client.put(
        f"/role/{role_id}",
        json={
            "name": fetched.json()["name"],
            "description": "Can now write customers",
            "permissions": ["customers:read", "customers:write"],
        },
    )
    assert updated.status_code == 200
    assert updated.json()["permissions"] == ["customers:read", "customers:write"]

    deleted = client.delete(f"/role/{role_id}")
    assert deleted.status_code == 204
    assert client.get(f"/role/{role_id}").status_code == 404


def test_role_cannot_grant_order_write(client):
    response = client.post(
        "/role/",
        json={
            "name": f"order_editor_{uuid4().hex[:8]}",
            "description": "Should be rejected",
            "permissions": ["orders:write"],
        },
    )

    assert response.status_code == 400
    assert "cannot be assigned" in response.json()["detail"]


def test_delete_role_in_use(client):
    role_id = client.get("/role/").json()[0]["id"]
    username = f"assigned_{uuid4().hex[:8]}"
    create_user(client, username, role_id)

    response = client.delete(f"/role/{role_id}")

    assert response.status_code == 400
    assert "assigned to users" in response.json()["detail"]


def test_configurable_permissions_take_effect(client):
    created_role = client.post(
        "/role/",
        json={
            "name": f"reader_{uuid4().hex[:8]}",
            "description": "Read only",
            "permissions": ["customers:read"],
        },
    )
    role_id = created_role.json()["id"]
    credentials = create_user(client, f"reader_{uuid4().hex[:8]}", role_id)

    assert client.get("/customer/", auth=credentials).status_code == 200
    assert client.post(
        "/customer/",
        json={"name": "Blocked", "email": f"blocked-{uuid4().hex[:8]}@mail.com"},
        auth=credentials,
    ).status_code == 403

    client.put(
        f"/role/{role_id}",
        json={
            "name": created_role.json()["name"],
            "description": "Read and write",
            "permissions": ["customers:read", "customers:write"],
        },
    )

    allowed = client.post(
        "/customer/",
        json={"name": "Allowed", "email": f"allowed-{uuid4().hex[:8]}@mail.com"},
        auth=credentials,
    )
    assert allowed.status_code == 201
