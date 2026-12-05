from dataclasses import dataclass
from uuid import UUID, uuid4

from security.domain.password_hasher import PasswordHasher

from .errors import InvalidCredentialsError, InvalidUserError
from .user_status import UserStatus


# Use dataclass and not use Pydantic to avoid attach fastapi with domain models
@dataclass
class User:
    id: UUID
    username: str
    password: str  # Hash del password, nunca texto plano
    email: str
    name: str
    status: UserStatus = UserStatus.ACTIVE
    role_id: UUID | None = None

    @staticmethod
    def create(
        username: str,
        password_hash: str,
        email: str,
        name: str,
        role_id: UUID,
    ) -> "User":
        User._validate_common(username=username, email=email, name=name)

        if not password_hash:
            raise InvalidUserError("User password is required")

        if role_id is None:
            raise InvalidUserError("User role is required")

        return User(
            id=uuid4(),
            username=username,
            password=password_hash,
            email=email,
            name=name,
            status=UserStatus.ACTIVE,
            role_id=role_id,
        )

    def update(self, username: str, email: str, name: str) -> None:
        User._validate_common(username=username, email=email, name=name)

        self.username = username
        self.email = email
        self.name = name

    def change_status(self, status: UserStatus) -> None:
        try:
            self.status = UserStatus(status)
        except ValueError as exc:
            raise InvalidUserError(f"Invalid user status: {status}") from exc

    def change_role(self, role_id: UUID) -> None:
        if role_id is None:
            raise InvalidUserError("User role is required")
        self.role_id = role_id

    def change_password(
        self,
        current_password: str,
        new_password: str,
        password_hasher: PasswordHasher,
    ) -> None:
        if not password_hasher.verify(current_password, self.password):
            raise InvalidCredentialsError("Current password is incorrect")

        if not new_password:
            raise InvalidUserError("New password is required")

        self.password = password_hasher.hash(new_password)

    @staticmethod
    def _validate_common(username: str, email: str, name: str) -> None:
        if not username:
            raise InvalidUserError("User username is required")

        if not name:
            raise InvalidUserError("User name is required")

        if "@" not in email:
            raise InvalidUserError("User email is required")
