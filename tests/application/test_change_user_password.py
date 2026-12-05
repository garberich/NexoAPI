from uuid import uuid4

import pytest

from roles.application.ensure_default_roles import EnsureDefaultRolesUseCase
from tests.fakes.fake_password_hasher import FakePasswordHasher
from tests.fakes.in_memory_role_repository import InMemoryRoleRepository
from tests.fakes.in_memory_user_repository import InMemoryUserRepository
from tests.fakes.in_memory_user_role_lookup import InMemoryUserRoleLookup
from users.application.change_user_password import ChangeUserPasswordUseCase
from users.application.create_user import CreateUserUseCase
from users.domain.errors import InvalidCredentialsError, UserNotFoundError


def make_context():
    user_repository = InMemoryUserRepository()
    role_repository = InMemoryRoleRepository()
    EnsureDefaultRolesUseCase(role_repository).execute()
    hasher = FakePasswordHasher()
    user = CreateUserUseCase(
        user_repository,
        hasher,
        InMemoryUserRoleLookup(role_repository),
    ).execute(
        username="tester",
        password="secret123",
        email="password@mail.com",
        name="Test User",
    )
    return user_repository, hasher, user


def test_change_user_password_successfully():
    user_repository, hasher, user = make_context()

    updated = ChangeUserPasswordUseCase(user_repository, hasher).execute(
        user.id, "secret123", "new-secret456"
    )

    assert updated.password == hasher.hash("new-secret456")
    assert user_repository.get_by_id(user.id).password == hasher.hash("new-secret456")


def test_change_password_with_wrong_current_password():
    user_repository, hasher, user = make_context()

    with pytest.raises(InvalidCredentialsError):
        ChangeUserPasswordUseCase(user_repository, hasher).execute(
            user.id, "wrong", "new-secret456"
        )

    assert user_repository.get_by_id(user.id).password == hasher.hash("secret123")


def test_change_password_of_missing_user():
    user_repository, hasher, _ = make_context()

    with pytest.raises(UserNotFoundError):
        ChangeUserPasswordUseCase(user_repository, hasher).execute(
            uuid4(), "secret123", "new-secret456"
        )
