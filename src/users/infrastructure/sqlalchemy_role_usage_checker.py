from uuid import UUID

from sqlalchemy.orm import Session

from roles.domain.role_usage_checker import RoleUsageChecker
from users.infrastructure.db.models import UserModel


class SqlAlchemyRoleUsageChecker(RoleUsageChecker):
    def __init__(self, db: Session):
        self.db = db

    def count_users(self, role_id: UUID) -> int:
        return (
            self.db.query(UserModel)
            .filter(UserModel.role_id == role_id)
            .count()
        )
