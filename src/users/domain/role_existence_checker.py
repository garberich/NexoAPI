from typing import Protocol
from uuid import UUID


class UserRoleLookup(Protocol):
    def exists(self, role_id: UUID) -> bool:
        ...

    def get_id_by_name(self, name: str) -> UUID | None:
        ...
