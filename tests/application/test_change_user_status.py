from uuid import uuid4

import pytest

from roles.application.ensure_default_roles import EnsureDefaultRolesUseCase
from tests.fakes.fake_password_hasher import FakePasswordHasher
from tests.fakes.in_memory_role_repository import InMemoryRoleRepository
from tests.fakes.in_memory_user_repository import InMemoryUserRepository
from tests.fakes.in_memory_user_role_lookup import InMemoryUserRoleLookup
from users.application.change_user_status import ChangeUserStatusUseCase
from users.application.create_user import CreateUserUseCase
from users.domain.errors import UserNotFoundError
from users.domain.user_status import UserStatus


def make_context():
    user_repository = InMemoryUserRepository()
    role_repository = InMemoryRoleRepository()
    EnsureDefaultRolesUseCase(role_repository).execute()
    user = CreateUserUseCase(
        user_repository,
        FakePasswordHasher(),
        InMemoryUserRoleLookup(role_repository),
    ).execute(
        username="tester",
        password="secret123",
        email="status@mail.com",
        name="Test User",
    )
    return user_repository, user


def test_change_user_status_successfully():
    user_repository, user = make_context()

    updated = ChangeUserStatusUseCase(user_repository).execute(
        user.id, UserStatus.INACTIVE
    )

    assert updated.status is UserStatus.INACTIVE
    assert user_repository.get_by_id(user.id).status is UserStatus.INACTIVE


def test_change_status_of_missing_user():
    user_repository, _ = make_context()

    with pytest.raises(UserNotFoundError):
        ChangeUserStatusUseCase(user_repository).execute(uuid4(), UserStatus.INACTIVE)
