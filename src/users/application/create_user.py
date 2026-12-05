from uuid import UUID

from security.domain.password_hasher import PasswordHasher
from users.domain.errors import (
    AdminRoleMissingError,
    InvalidUserError,
    UserAlreadyExistsError,
)
from users.domain.role_existence_checker import UserRoleLookup
from users.domain.user import User
from users.domain.user_repository import UserRepository


class CreateUserUseCase:
    def __init__(
        self,
        user_repository: UserRepository,
        password_hasher: PasswordHasher,
        role_lookup: UserRoleLookup,
    ):
        self.user_repository = user_repository
        self.password_hasher = password_hasher
        self.role_lookup = role_lookup

    def execute(
        self,
        username: str,
        password: str,
        email: str,
        name: str,
        role_id: UUID | None = None,
    ) -> User:
        if self.user_repository.get_by_username(username) is not None:
            raise UserAlreadyExistsError(
                f"User with username {username} already exists"
            )

        if self.user_repository.get_by_email(email) is not None:
            raise UserAlreadyExistsError(f"User with email {email} already exists")

        # El primer usuario del sistema recibe el rol ADMIN por bootstrap.
        if self.user_repository.count() == 0:
            role_id = self.role_lookup.get_id_by_name("ADMIN")
            if role_id is None:
                raise AdminRoleMissingError("Default ADMIN role is missing")
        else:
            role_id = role_id or self.role_lookup.get_id_by_name("OPERATOR")
            if role_id is None or not self.role_lookup.exists(role_id):
                raise InvalidUserError(f"Role with id {role_id} does not exist")

        user = User.create(
            username=username,
            password_hash=self.password_hasher.hash(password),
            email=email,
            name=name,
            role_id=role_id,
        )
        self.user_repository.save(user)
        return user
