from uuid import UUID

from roles.domain.errors import RoleInUseError, RoleNotFoundError
from roles.domain.role_repository import RoleRepository
from roles.domain.role_usage_checker import RoleUsageChecker


class DeleteRoleUseCase:
    def __init__(
        self,
        role_repository: RoleRepository,
        role_usage_checker: RoleUsageChecker,
    ):
        self.role_repository = role_repository
        self.role_usage_checker = role_usage_checker

    def execute(self, role_id: UUID) -> None:
        if self.role_repository.get_by_id(role_id) is None:
            raise RoleNotFoundError(f"Role with id {role_id} not found")

        if self.role_usage_checker.count_users(role_id) > 0:
            raise RoleInUseError(f"Role with id {role_id} is assigned to users")

        self.role_repository.delete(role_id)
