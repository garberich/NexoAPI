from uuid import uuid4

import pytest

from roles.application.ensure_default_roles import EnsureDefaultRolesUseCase
from tests.fakes.fake_password_hasher import FakePasswordHasher
from tests.fakes.in_memory_role_repository import InMemoryRoleRepository
from tests.fakes.in_memory_user_repository import InMemoryUserRepository
from tests.fakes.in_memory_user_role_lookup import InMemoryUserRoleLookup
from users.application.create_user import CreateUserUseCase
from users.application.update_user import UpdateUserUseCase
from users.domain.errors import UserAlreadyExistsError, UserNotFoundError


def make_context():
    user_repository = InMemoryUserRepository()
    role_repository = InMemoryRoleRepository()
    EnsureDefaultRolesUseCase(role_repository).execute()
    create = CreateUserUseCase(
        user_repository,
        FakePasswordHasher(),
        InMemoryUserRoleLookup(role_repository),
    )
    return user_repository, create


def test_update_user_successfully():
    user_repository, create = make_context()
    user = create.execute(
        username="tester",
        password="secret123",
        email="test@mail.com",
        name="Test User",
    )

    updated = UpdateUserUseCase(user_repository).execute(
        user_id=user.id,
        username="updated",
        email="updated@mail.com",
        name="Updated User",
    )

    assert updated.username == "updated"
    assert updated.email == "updated@mail.com"
    assert updated.name == "Updated User"
    assert user_repository.get_by_id(user.id).username == "updated"


def test_update_user_not_found():
    user_repository, _ = make_context()

    with pytest.raises(UserNotFoundError):
        UpdateUserUseCase(user_repository).execute(
            user_id=uuid4(),
            username="updated",
            email="updated@mail.com",
            name="Updated User",
        )


def test_update_user_with_duplicate_email():
    user_repository, create = make_context()
    create.execute(
        username="first",
        password="secret123",
        email="first@mail.com",
        name="First User",
    )
    second = create.execute(
        username="second",
        password="secret123",
        email="second@mail.com",
        name="Second User",
    )

    with pytest.raises(UserAlreadyExistsError):
        UpdateUserUseCase(user_repository).execute(
            user_id=second.id,
            username="second",
            email="first@mail.com",
            name="Second User",
        )
