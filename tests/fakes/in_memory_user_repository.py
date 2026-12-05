from uuid import UUID

from users.domain.user import User
from users.domain.user_repository import UserRepository


class InMemoryUserRepository(UserRepository):
    def __init__(self):
        self.users: list[User] = []

    def save(self, user: User) -> None:
        for index, existing in enumerate(self.users):
            if existing.id == user.id:
                self.users[index] = user
                return

        self.users.append(user)

    def get_by_id(self, user_id: UUID) -> User | None:
        return next((u for u in self.users if u.id == user_id), None)

    def get_by_username(self, username: str) -> User | None:
        return next((u for u in self.users if u.username == username), None)

    def get_by_email(self, email: str) -> User | None:
        return next((u for u in self.users if u.email == email), None)

    def count(self) -> int:
        return len(self.users)
