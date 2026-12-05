from uuid import UUID

from roles.domain.role import Role
from roles.domain.role_repository import RoleRepository


class InMemoryRoleRepository(RoleRepository):
    def __init__(self):
        self.roles: list[Role] = []

    def save(self, role: Role) -> None:
        for index, existing in enumerate(self.roles):
            if existing.id == role.id:
                self.roles[index] = role
                return
        self.roles.append(role)

    def get_by_id(self, role_id: UUID) -> Role | None:
        return next((r for r in self.roles if r.id == role_id), None)

    def get_by_name(self, name: str) -> Role | None:
        return next((r for r in self.roles if r.name == name), None)

    def list(self) -> list[Role]:
        return list(self.roles)

    def delete(self, role_id: UUID) -> None:
        self.roles = [r for r in self.roles if r.id != role_id]
