from roles.domain.default_roles import DEFAULT_ROLES
from roles.domain.role import Role
from roles.domain.role_repository import RoleRepository


class EnsureDefaultRolesUseCase:
    def __init__(self, role_repository: RoleRepository):
        self.role_repository = role_repository

    def execute(self) -> None:
        if self.role_repository.list():
            return

        for name, permissions in DEFAULT_ROLES.items():
            self.role_repository.save(
                Role.create(name=name, description=f"Default {name} role", permissions=permissions)
            )
