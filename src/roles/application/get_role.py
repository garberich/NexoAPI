from uuid import UUID

from roles.domain.errors import RoleNotFoundError
from roles.domain.role import Role
from roles.domain.role_repository import RoleRepository


class GetRoleUseCase:
    def __init__(self, role_repository: RoleRepository):
        self.role_repository = role_repository

    def execute(self, role_id: UUID) -> Role:
        role = self.role_repository.get_by_id(role_id)

        if role is None:
            raise RoleNotFoundError(f"Role with id {role_id} not found")

        return role
