import pytest

from roles.application.ensure_default_roles import EnsureDefaultRolesUseCase
from tests.fakes.fake_password_hasher import FakePasswordHasher
from tests.fakes.in_memory_role_repository import InMemoryRoleRepository
from tests.fakes.in_memory_user_repository import InMemoryUserRepository
from tests.fakes.in_memory_user_role_lookup import InMemoryUserRoleLookup
from users.application.authenticate_user import AuthenticateUserUseCase
from users.application.create_user import CreateUserUseCase
from users.domain.errors import InactiveUserError, InvalidCredentialsError
from users.domain.user_status import UserStatus


def make_user():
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
        email="test@mail.com",
        name="Test User",
    )
    return user_repository, user


def test_authenticate_successfully():
    repository, _ = make_user()
    use_case = AuthenticateUserUseCase(repository, FakePasswordHasher())

    user = use_case.execute("tester", "secret123")

    assert user.username == "tester"


def test_authenticate_with_wrong_password():
    repository, _ = make_user()
    use_case = AuthenticateUserUseCase(repository, FakePasswordHasher())

    with pytest.raises(InvalidCredentialsError):
        use_case.execute("tester", "wrong")


def test_inactive_user_cannot_authenticate():
    repository, user = make_user()
    user.change_status(UserStatus.INACTIVE)
    repository.save(user)
    use_case = AuthenticateUserUseCase(repository, FakePasswordHasher())

    with pytest.raises(InactiveUserError):
        use_case.execute("tester", "secret123")
