from uuid import UUID

from tests.fakes.in_memory_role_repository import InMemoryRoleRepository
from users.domain.role_existence_checker import UserRoleLookup


class InMemoryUserRoleLookup(UserRoleLookup):
    def __init__(self, role_repository: InMemoryRoleRepository):
        self.role_repository = role_repository

    def exists(self, role_id: UUID) -> bool:
        return self.role_repository.get_by_id(role_id) is not None

    def get_id_by_name(self, name: str) -> UUID | None:
        role = self.role_repository.get_by_name(name)
        return role.id if role is not None else None
