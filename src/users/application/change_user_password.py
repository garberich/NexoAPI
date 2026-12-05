from uuid import UUID

from security.domain.password_hasher import PasswordHasher
from users.domain.errors import UserNotFoundError
from users.domain.user import User
from users.domain.user_repository import UserRepository


class ChangeUserPasswordUseCase:
    def __init__(
        self,
        user_repository: UserRepository,
        password_hasher: PasswordHasher,
    ):
        self.user_repository = user_repository
        self.password_hasher = password_hasher

    def execute(
        self, user_id: UUID, current_password: str, new_password: str
    ) -> User:
        user = self.user_repository.get_by_id(user_id)

        if user is None:
            raise UserNotFoundError(f"User with id {user_id} not found")

        user.change_password(
            current_password=current_password,
            new_password=new_password,
            password_hasher=self.password_hasher,
        )
        self.user_repository.save(user)
        return user
