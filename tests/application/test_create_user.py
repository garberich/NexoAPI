import pytest

from roles.application.ensure_default_roles import EnsureDefaultRolesUseCase
from tests.fakes.fake_password_hasher import FakePasswordHasher
from tests.fakes.in_memory_role_repository import InMemoryRoleRepository
from tests.fakes.in_memory_user_repository import InMemoryUserRepository
from tests.fakes.in_memory_user_role_lookup import InMemoryUserRoleLookup
from users.application.create_user import CreateUserUseCase
from users.domain.errors import InvalidUserError, UserAlreadyExistsError


def make_use_case():
    user_repository = InMemoryUserRepository()
    role_repository = InMemoryRoleRepository()
    EnsureDefaultRolesUseCase(role_repository).execute()
    use_case = CreateUserUseCase(
        user_repository,
        FakePasswordHasher(),
        InMemoryUserRoleLookup(role_repository),
    )
    return use_case, user_repository, role_repository


def test_first_user_becomes_admin():
    use_case, repo, _ = make_use_case()

    admin = use_case.execute(
        username="admin",
        password="secret123",
        email="admin@mail.com",
        name="Admin",
    )

    assert repo.count() == 1
    assert admin.role_id == repo.users[0].role_id


def test_create_user_with_selected_role():
    use_case, repo, role_repository = make_use_case()
    use_case.execute(
        username="admin",
        password="secret123",
        email="admin@mail.com",
        name="Admin",
    )
    operator_role_id = role_repository.get_by_name("OPERATOR").id

    user = use_case.execute(
        username="tester",
        password="secret123",
        email="test@mail.com",
        name="Test User",
        role_id=operator_role_id,
    )

    assert user.role_id == operator_role_id
    assert repo.count() == 2


def test_create_user_with_unknown_role():
    use_case, _, _ = make_use_case()
    from uuid import uuid4

    use_case.execute(
        username="admin",
        password="secret123",
        email="admin@mail.com",
        name="Admin",
    )

    with pytest.raises(InvalidUserError):
        use_case.execute(
            username="tester",
            password="secret123",
            email="test@mail.com",
            name="Test User",
            role_id=uuid4(),
        )


def test_create_user_with_existing_email():
    use_case, _, _ = make_use_case()
    use_case.execute(
        username="admin",
        password="secret123",
        email="admin@mail.com",
        name="Admin",
    )
    use_case.execute(
        username="first",
        password="secret123",
        email="duplicate@mail.com",
        name="First User",
    )

    with pytest.raises(UserAlreadyExistsError):
        use_case.execute(
            username="second",
            password="secret123",
            email="duplicate@mail.com",
            name="Second User",
        )
