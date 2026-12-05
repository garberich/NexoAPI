from security.domain.permission import Permission
from tests.fakes.in_memory_role_repository import InMemoryRoleRepository
from roles.application.ensure_default_roles import EnsureDefaultRolesUseCase


def test_ensure_default_roles_creates_roles():
    repository = InMemoryRoleRepository()
    use_case = EnsureDefaultRolesUseCase(repository)

    use_case.execute()

    assert {role.name for role in repository.list()} == {"ADMIN", "OPERATOR", "VIEWER"}
    admin = repository.get_by_name("ADMIN")
    assert Permission.USER_WRITE in admin.permissions
    assert Permission.ORDER_WRITE not in admin.permissions


def test_ensure_default_roles_is_idempotent():
    repository = InMemoryRoleRepository()
    use_case = EnsureDefaultRolesUseCase(repository)

    use_case.execute()
    use_case.execute()

    assert len(repository.list()) == 3
