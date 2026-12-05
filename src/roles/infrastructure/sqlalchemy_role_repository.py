from typing import Optional
from uuid import UUID

from sqlalchemy import select
from sqlalchemy.orm import Session

from roles.domain.role import Role
from roles.domain.role_repository import RoleRepository
from roles.infrastructure.db.models import RoleModel, role_permissions
from security.domain.permission import Permission


class SqlAlchemyRoleRepository(RoleRepository):
    def __init__(self, db: Session):
        self.db = db

    def save(self, role: Role) -> None:
        model = self.db.get(RoleModel, role.id)

        if model is None:
            model = RoleModel(id=role.id, name=role.name, description=role.description)
            self.db.add(model)
        else:
            model.name = role.name
            model.description = role.description

        self.db.execute(
            role_permissions.delete().where(role_permissions.c.role_id == role.id)
        )
        for permission in role.permissions:
            self.db.execute(
                role_permissions.insert().values(
                    role_id=role.id,
                    permission=permission.value,
                )
            )

        self.db.commit()

    def get_by_id(self, role_id: UUID) -> Optional[Role]:
        return self._to_domain(self.db.get(RoleModel, role_id))

    def get_by_name(self, name: str) -> Optional[Role]:
        model = self.db.query(RoleModel).filter(RoleModel.name == name).first()
        return self._to_domain(model)

    def list(self) -> list[Role]:
        return [self._to_domain(model) for model in self.db.query(RoleModel).all()]

    def delete(self, role_id: UUID) -> None:
        self.db.execute(
            role_permissions.delete().where(role_permissions.c.role_id == role_id)
        )
        model = self.db.get(RoleModel, role_id)
        if model is not None:
            self.db.delete(model)
        self.db.commit()

    def _to_domain(self, model: RoleModel | None) -> Optional[Role]:
        if model is None:
            return None

        permission_values = self.db.execute(
            select(role_permissions.c.permission).where(
                role_permissions.c.role_id == model.id
            )
        ).scalars().all()

        return Role(
            id=model.id,
            name=model.name,
            description=model.description,
            permissions={Permission(value) for value in permission_values},
        )
