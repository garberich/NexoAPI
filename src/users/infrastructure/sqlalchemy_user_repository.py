from typing import Optional
from uuid import UUID

from sqlalchemy.orm import Session

from users.domain.user import User
from users.domain.user_repository import UserRepository
from users.domain.user_status import UserStatus
from users.infrastructure.db.models import UserModel


class SqlAlchemyUserRepository(UserRepository):
    def __init__(self, db: Session):
        self.db = db

    def save(self, user: User) -> None:
        model = self.db.get(UserModel, user.id)

        if model is None:
            model = UserModel(
                id=user.id,
                username=user.username,
                password=user.password,
                email=user.email,
                name=user.name,
                status=user.status,
                role_id=user.role_id,
            )
            self.db.add(model)
        else:
            model.username = user.username
            model.password = user.password
            model.email = user.email
            model.name = user.name
            model.status = user.status
            model.role_id = user.role_id

        self.db.commit()

    def get_by_id(self, user_id: UUID) -> Optional[User]:
        return self._to_domain(self.db.get(UserModel, user_id))

    def get_by_username(self, username: str) -> Optional[User]:
        model = (
            self.db.query(UserModel)
            .filter(UserModel.username == username)
            .first()
        )
        return self._to_domain(model)

    def get_by_email(self, email: str) -> Optional[User]:
        model = (
            self.db.query(UserModel)
            .filter(UserModel.email == email)
            .first()
        )
        return self._to_domain(model)

    def count(self) -> int:
        return self.db.query(UserModel).count()

    def _to_domain(self, model: UserModel | None) -> Optional[User]:
        if model is None:
            return None

        return User(
            id=model.id,
            username=model.username,
            password=model.password,
            email=model.email,
            name=model.name,
            status=UserStatus(model.status),
            role_id=model.role_id,
        )
