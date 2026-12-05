from sqlalchemy import Column, ForeignKey, String, Table, Uuid

from infrastructure.db.base import Base


class RoleModel(Base):
    __tablename__ = "roles"

    id = Column(Uuid(as_uuid=True), primary_key=True)
    name = Column(String(100), unique=True, nullable=False)
    description = Column(String(500), nullable=False)


role_permissions = Table(
    "role_permissions",
    Base.metadata,
    Column(
        "role_id",
        Uuid(as_uuid=True),
        ForeignKey("roles.id", ondelete="CASCADE"),
        primary_key=True,
    ),
    Column("permission", String(100), primary_key=True),
)
