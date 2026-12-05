from uuid import uuid4

import pytest

from roles.application.create_role import CreateRoleUseCase
from roles.application.delete_role import DeleteRoleUseCase
from roles.domain.errors import RoleInUseError, RoleNotFoundError
from tests.fakes.in_memory_role_repository import InMemoryRoleRepository
from tests.fakes.in_memory_role_usage_checker import InMemoryRoleUsageChecker
from tests.fakes.in_memory_user_repository import InMemoryUserRepository


def make_use_case():
    role_repository = InMemoryRoleRepository()
    user_repository = InMemoryUserRepository()
    use_case = DeleteRoleUseCase(
        role_repository,
        InMemoryRoleUsageChecker(user_repository),
    )
    return use_case, role_repository, user_repository


def test_delete_role_successfully():
    use_case, role_repository, _ = make_use_case()
    role = CreateRoleUseCase(role_repository).execute("Temp", "Temp", [])

    use_case.execute(role.id)

    assert role_repository.get_by_id(role.id) is None


def test_delete_role_in_use():
    use_case, role_repository, user_repository = make_use_case()
    role = CreateRoleUseCase(role_repository).execute("Assigned", "Assigned", [])
    user_repository.users.append(
        type("UserStub", (), {"role_id": role.id})()
    )

    with pytest.raises(RoleInUseError):
        use_case.execute(role.id)


def test_delete_role_not_found():
    use_case, _, _ = make_use_case()

    with pytest.raises(RoleNotFoundError):
        use_case.execute(uuid4())
