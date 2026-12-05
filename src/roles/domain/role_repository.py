from abc import ABC, abstractmethod
from uuid import UUID

from .role import Role


class RoleRepository(ABC):
    @abstractmethod
    def save(self, role: Role) -> None:
        pass

    @abstractmethod
    def get_by_id(self, role_id: UUID) -> Role | None:
        pass

    @abstractmethod
    def get_by_name(self, name: str) -> Role | None:
        pass

    @abstractmethod
    def list(self) -> list[Role]:
        pass

    @abstractmethod
    def delete(self, role_id: UUID) -> None:
        pass
