from uuid import UUID

from users.domain.errors import UserNotFoundError
from users.domain.user import User
from users.domain.user_repository import UserRepository
from users.domain.user_status import UserStatus


class ChangeUserStatusUseCase:
    def __init__(self, user_repository: UserRepository):
        self.user_repository = user_repository

    def execute(self, user_id: UUID, status: UserStatus) -> User:
        user = self.user_repository.get_by_id(user_id)

        if user is None:
            raise UserNotFoundError(f"User with id {user_id} not found")

        user.change_status(status)
        self.user_repository.save(user)
        return user
