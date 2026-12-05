from uuid import UUID

from users.domain.errors import InvalidUserError, UserNotFoundError
from users.domain.role_existence_checker import UserRoleLookup
from users.domain.user import User
from users.domain.user_repository import UserRepository


class ChangeUserRoleUseCase:
    def __init__(
        self,
        user_repository: UserRepository,
        role_lookup: UserRoleLookup,
    ):
        self.user_repository = user_repository
        self.role_lookup = role_lookup

    def execute(self, user_id: UUID, role_id: UUID) -> User:
        user = self.user_repository.get_by_id(user_id)

        if user is None:
            raise UserNotFoundError(f"User with id {user_id} not found")

        if not self.role_lookup.exists(role_id):
            raise InvalidUserError(f"Role with id {role_id} does not exist")

        user.change_role(role_id)
        self.user_repository.save(user)
        return user
