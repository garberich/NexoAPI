from uuid import uuid4

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from src.main import app
from infrastructure.db.base import Base
from infrastructure.db.dependencies import get_db
from roles.application.ensure_default_roles import EnsureDefaultRolesUseCase
from roles.infrastructure.sqlalchemy_role_repository import SqlAlchemyRoleRepository
from roles.infrastructure.sqlalchemy_user_role_lookup import SqlAlchemyUserRoleLookup
from security.infrastructure.pbkdf2_password_hasher import Pbkdf2PasswordHasher
from users.application.create_user import CreateUserUseCase
from users.infrastructure.sqlalchemy_user_repository import SqlAlchemyUserRepository

# Engine único para TODOS los tests
SQLALCHEMY_DATABASE_URL = "sqlite:///:memory:"

engine = create_engine(
    SQLALCHEMY_DATABASE_URL,
    connect_args={"check_same_thread": False},
    poolclass=StaticPool,  # 🔥 CLAVE
)

TestingSessionLocal = sessionmaker(
    autocommit=False,
    autoflush=False,
    bind=engine,
)

# Crear tablas UNA SOLA VEZ
Base.metadata.create_all(bind=engine)


@pytest.fixture(scope="session", autouse=True)
def bootstrap_data():
    """Roles por defecto y usuario ADMIN inicial para no depender del orden."""
    db = TestingSessionLocal()
    try:
        role_repository = SqlAlchemyRoleRepository(db)
        EnsureDefaultRolesUseCase(role_repository).execute()

        user_repository = SqlAlchemyUserRepository(db)
        role_lookup = SqlAlchemyUserRoleLookup(db)
        if user_repository.count() == 0:
            CreateUserUseCase(
                user_repository,
                Pbkdf2PasswordHasher(),
                role_lookup,
            ).execute(
                username="admin",
                password="admin123",
                email="admin@test.com",
                name="Admin",
            )
    finally:
        db.close()


def override_get_db():
    db = TestingSessionLocal()
    try:
        yield db
    finally:
        db.close()


app.dependency_overrides[get_db] = override_get_db


@pytest.fixture()
def client():
    with TestClient(app) as c:
        c.auth = ("admin", "admin123")
        yield c


@pytest.fixture()
def role_ids(client):
    roles = client.get("/role/").json()
    return {role["name"]: role["id"] for role in roles}


@pytest.fixture()
def operator_credentials(client, role_ids):
    username = f"operator_{uuid4().hex[:8]}"
    response = client.post(
        "/user/",
        json={
            "username": username,
            "password": "operator123",
            "email": f"operator-{username}@mail.com",
            "name": "Operator",
            "role_id": role_ids["OPERATOR"],
        },
    )
    assert response.status_code == 201
    return (username, "operator123")


@pytest.fixture()
def viewer_credentials(client, role_ids):
    username = f"viewer_{uuid4().hex[:8]}"
    response = client.post(
        "/user/",
        json={
            "username": username,
            "password": "viewer123",
            "email": f"viewer-{username}@mail.com",
            "name": "Viewer",
            "role_id": role_ids["VIEWER"],
        },
    )
    assert response.status_code == 201
    return (username, "viewer123")
