import pytest

from roles.application.create_role import CreateRoleUseCase
from roles.domain.errors import InvalidRoleError, RoleAlreadyExistsError
from security.domain.permission import Permission
from tests.fakes.in_memory_role_repository import InMemoryRoleRepository


def test_create_role_successfully():
    repository = InMemoryRoleRepository()
    use_case = CreateRoleUseCase(repository)

    role = use_case.execute(
        name="Manager",
        description="Can manage customers",
        permissions=[Permission.CUSTOMER_READ, Permission.CUSTOMER_WRITE],
    )

    assert role.name == "Manager"
    assert role.permissions == {Permission.CUSTOMER_READ, Permission.CUSTOMER_WRITE}
    assert repository.get_by_id(role.id) is role


def test_create_role_with_duplicate_name():
    repository = InMemoryRoleRepository()
    use_case = CreateRoleUseCase(repository)
    use_case.execute(name="Manager", description="First", permissions=[])

    with pytest.raises(RoleAlreadyExistsError):
        use_case.execute(name="Manager", description="Second", permissions=[])


def test_create_role_with_forbidden_permission():
    use_case = CreateRoleUseCase(InMemoryRoleRepository())

    with pytest.raises(InvalidRoleError):
        use_case.execute(
            name="Invalid",
            description="Cannot modify orders",
            permissions=[Permission.ORDER_WRITE],
        )
