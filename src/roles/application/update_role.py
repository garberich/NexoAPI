from uuid import UUID

from security.domain.permission import Permission
from roles.domain.errors import RoleAlreadyExistsError, RoleNotFoundError
from roles.domain.role import Role
from roles.domain.role_repository import RoleRepository


class UpdateRoleUseCase:
    def __init__(self, role_repository: RoleRepository):
        self.role_repository = role_repository

    def execute(
        self,
        role_id: UUID,
        name: str,
        description: str,
        permissions: set[Permission] | list[Permission],
    ) -> Role:
        role = self.role_repository.get_by_id(role_id)

        if role is None:
            raise RoleNotFoundError(f"Role with id {role_id} not found")

        existing = self.role_repository.get_by_name(name)
        if existing is not None and existing.id != role_id:
            raise RoleAlreadyExistsError(f"Role with name {name} already exists")

        role.update(name=name, description=description, permissions=permissions)
        self.role_repository.save(role)
        return role
