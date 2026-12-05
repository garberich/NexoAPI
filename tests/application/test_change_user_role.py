from uuid import uuid4

import pytest

from roles.application.ensure_default_roles import EnsureDefaultRolesUseCase
from tests.fakes.fake_password_hasher import FakePasswordHasher
from tests.fakes.in_memory_role_repository import InMemoryRoleRepository
from tests.fakes.in_memory_user_repository import InMemoryUserRepository
from tests.fakes.in_memory_user_role_lookup import InMemoryUserRoleLookup
from users.application.change_user_role import ChangeUserRoleUseCase
from users.application.create_user import CreateUserUseCase
from users.domain.errors import InvalidUserError, UserNotFoundError


def make_context():
    user_repository = InMemoryUserRepository()
    role_repository = InMemoryRoleRepository()
    EnsureDefaultRolesUseCase(role_repository).execute()
    lookup = InMemoryUserRoleLookup(role_repository)
    user = CreateUserUseCase(user_repository, FakePasswordHasher(), lookup).execute(
        username="tester",
        password="secret123",
        email="role@mail.com",
        name="Test User",
    )
    return user_repository, role_repository, lookup, user


def test_change_user_role_successfully():
    user_repository, role_repository, lookup, user = make_context()
    viewer_role_id = role_repository.get_by_name("VIEWER").id

    updated = ChangeUserRoleUseCase(user_repository, lookup).execute(
        user.id, viewer_role_id
    )

    assert updated.role_id == viewer_role_id
    assert user_repository.get_by_id(user.id).role_id == viewer_role_id


def test_change_role_with_unknown_role():
    user_repository, _, lookup, user = make_context()

    with pytest.raises(InvalidUserError):
        ChangeUserRoleUseCase(user_repository, lookup).execute(user.id, uuid4())


def test_change_role_of_missing_user():
    user_repository, _, lookup, _ = make_context()

    with pytest.raises(UserNotFoundError):
        ChangeUserRoleUseCase(user_repository, lookup).execute(uuid4(), uuid4())
