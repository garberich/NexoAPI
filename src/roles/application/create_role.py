from security.domain.permission import Permission
from roles.domain.errors import RoleAlreadyExistsError
from roles.domain.role import Role
from roles.domain.role_repository import RoleRepository


class CreateRoleUseCase:
    def __init__(self, role_repository: RoleRepository):
        self.role_repository = role_repository

    def execute(
        self,
        name: str,
        description: str,
        permissions: set[Permission] | list[Permission],
    ) -> Role:
        if self.role_repository.get_by_name(name) is not None:
            raise RoleAlreadyExistsError(f"Role with name {name} already exists")

        role = Role.create(
            name=name,
            description=description,
            permissions=permissions,
        )
        self.role_repository.save(role)
        return role
