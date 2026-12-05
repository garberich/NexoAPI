from uuid import uuid4

import pytest

from tests.fakes.fake_password_hasher import FakePasswordHasher
from users.domain.errors import InvalidCredentialsError
from users.domain.user import User
from users.domain.user_status import UserStatus


def make_user(**overrides) -> User:
    data = {
        "username": "tester",
        "password_hash": FakePasswordHasher().hash("secret123"),
        "email": "test@mail.com",
        "name": "Test User",
        "role_id": uuid4(),
    }
    data.update(overrides)
    return User.create(**data)


def test_create_user_with_valid_email():
    user = make_user()

    assert user.username == "tester"
    assert user.email == "test@mail.com"
    assert user.name == "Test User"
    assert user.status is UserStatus.ACTIVE
    assert user.role_id is not None
    assert user.id is not None


def test_create_user_with_invalid_email():
    with pytest.raises(ValueError):
        make_user(email="invalid-email")


def test_password_is_stored_as_hash():
    hasher = FakePasswordHasher()
    user = make_user(password_hash=hasher.hash("secret123"))

    assert user.password == "hashed:secret123"
    assert hasher.verify("secret123", user.password) is True
    assert hasher.verify("wrong", user.password) is False


def test_update_user():
    user = make_user()
    user.update(username="new_user", email="new@mail.com", name="New Name")

    assert user.username == "new_user"
    assert user.email == "new@mail.com"
    assert user.name == "New Name"


def test_change_user_status():
    user = make_user()
    user.change_status(UserStatus.INACTIVE)

    assert user.status is UserStatus.INACTIVE


def test_change_status_with_invalid_value():
    user = make_user()

    with pytest.raises(ValueError):
        user.change_status("UNKNOWN")


def test_change_user_role():
    user = make_user()
    new_role_id = uuid4()
    user.change_role(new_role_id)

    assert user.role_id == new_role_id


def test_change_password_with_correct_current_password():
    hasher = FakePasswordHasher()
    user = make_user()
    user.change_password("secret123", "new-secret456", hasher)

    assert user.password == hasher.hash("new-secret456")
    assert hasher.verify("secret123", user.password) is False


def test_change_password_with_incorrect_current_password():
    user = make_user()

    with pytest.raises(InvalidCredentialsError):
        user.change_password("wrong", "new-secret456", FakePasswordHasher())

    assert user.password == "hashed:secret123"
