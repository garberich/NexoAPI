from security.domain.password_hasher import PasswordHasher
from users.domain.errors import InactiveUserError, InvalidCredentialsError
from users.domain.user import User
from users.domain.user_repository import UserRepository
from users.domain.user_status import UserStatus


class AuthenticateUserUseCase:
    def __init__(
        self,
        user_repository: UserRepository,
        password_hasher: PasswordHasher,
    ):
        self.user_repository = user_repository
        self.password_hasher = password_hasher

    def execute(self, username: str, password: str) -> User:
        user = self.user_repository.get_by_username(username)

        if user is None or not self.password_hasher.verify(password, user.password):
            raise InvalidCredentialsError("Invalid credentials")

        if user.status is not UserStatus.ACTIVE:
            raise InactiveUserError(f"User {username} is inactive")

        return user
