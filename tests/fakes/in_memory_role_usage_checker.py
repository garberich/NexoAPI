from uuid import UUID

from roles.domain.role_usage_checker import RoleUsageChecker
from tests.fakes.in_memory_user_repository import InMemoryUserRepository


class InMemoryRoleUsageChecker(RoleUsageChecker):
    def __init__(self, user_repository: InMemoryUserRepository):
        self.user_repository = user_repository

    def count_users(self, role_id: UUID) -> int:
        return sum(1 for user in self.user_repository.users if user.role_id == role_id)
