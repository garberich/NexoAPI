from uuid import UUID

from sqlalchemy.orm import Session

from roles.infrastructure.db.models import RoleModel
from users.domain.role_existence_checker import UserRoleLookup


class SqlAlchemyUserRoleLookup(UserRoleLookup):
    def __init__(self, db: Session):
        self.db = db

    def exists(self, role_id: UUID) -> bool:
        return self.db.get(RoleModel, role_id) is not None

    def get_id_by_name(self, name: str) -> UUID | None:
        model = self.db.query(RoleModel).filter(RoleModel.name == name).first()
        return model.id if model is not None else None
