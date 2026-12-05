from uuid import UUID

from users.domain.errors import UserAlreadyExistsError, UserNotFoundError
from users.domain.user import User
from users.domain.user_repository import UserRepository


class UpdateUserUseCase:
    def __init__(self, user_repository: UserRepository):
        self.user_repository = user_repository

    def execute(
        self,
        user_id: UUID,
        username: str,
        email: str,
        name: str,
    ) -> User:
        user = self.user_repository.get_by_id(user_id)

        if user is None:
            raise UserNotFoundError(f"User with id {user_id} not found")

        existing_by_username = self.user_repository.get_by_username(username)
        if existing_by_username is not None and existing_by_username.id != user_id:
            raise UserAlreadyExistsError(
                f"User with username {username} already exists"
            )

        existing_by_email = self.user_repository.get_by_email(email)
        if existing_by_email is not None and existing_by_email.id != user_id:
            raise UserAlreadyExistsError(f"User with email {email} already exists")

        user.update(username=username, email=email, name=name)
        self.user_repository.save(user)
        return user
