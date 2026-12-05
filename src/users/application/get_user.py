from uuid import UUID

from users.domain.errors import UserNotFoundError
from users.domain.user import User
from users.domain.user_repository import UserRepository


class GetUserUseCase:
    def __init__(self, user_repository: UserRepository):
        self.user_repository = user_repository

    def execute(self, user_id: UUID) -> User:
        user = self.user_repository.get_by_id(user_id)

        if user is None:
            raise UserNotFoundError(f"User with id {user_id} not found")

        return user
