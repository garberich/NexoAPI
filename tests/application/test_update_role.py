from uuid import uuid4

import pytest

from roles.application.create_role import CreateRoleUseCase
from roles.application.update_role import UpdateRoleUseCase
from roles.domain.errors import RoleAlreadyExistsError, RoleNotFoundError
from security.domain.permission import Permission
from tests.fakes.in_memory_role_repository import InMemoryRoleRepository


def test_update_role_successfully():
    repository = InMemoryRoleRepository()
    role = CreateRoleUseCase(repository).execute(
        name="Old", description="Old", permissions=[Permission.CUSTOMER_READ]
    )

    updated = UpdateRoleUseCase(repository).execute(
        role_id=role.id,
        name="New",
        description="New description",
        permissions=[Permission.USER_READ, Permission.USER_WRITE],
    )

    assert updated.name == "New"
    assert updated.description == "New description"
    assert updated.permissions == {Permission.USER_READ, Permission.USER_WRITE}
    assert repository.get_by_id(role.id).name == "New"


def test_update_role_not_found():
    repository = InMemoryRoleRepository()

    with pytest.raises(RoleNotFoundError):
        UpdateRoleUseCase(repository).execute(uuid4(), "New", "New", [])


def test_update_role_with_duplicate_name():
    repository = InMemoryRoleRepository()
    create = CreateRoleUseCase(repository)
    create.execute(name="First", description="First", permissions=[])
    second = create.execute(name="Second", description="Second", permissions=[])

    with pytest.raises(RoleAlreadyExistsError):
        UpdateRoleUseCase(repository).execute(second.id, "First", "Second", [])
