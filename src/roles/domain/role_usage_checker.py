from typing import Protocol
from uuid import UUID


class RoleUsageChecker(Protocol):
    def count_users(self, role_id: UUID) -> int:
        ...
