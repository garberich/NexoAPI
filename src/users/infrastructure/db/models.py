from sqlalchemy import Column, Enum, ForeignKey, String, Uuid

from infrastructure.db.base import Base
from users.domain.user_status import UserStatus


class UserModel(Base):
    __tablename__ = "users"

    id = Column(Uuid(as_uuid=True), primary_key=True)
    username = Column(String(255), unique=True, nullable=False)
    password = Column(String(255), nullable=False)
    email = Column(String(255), unique=True, nullable=False)
    name = Column(String(255), nullable=False)
    status = Column(
        Enum(UserStatus, values_callable=lambda enum: [member.value for member in enum]),
        nullable=False,
        default=UserStatus.ACTIVE,
    )
    role_id = Column(
        Uuid(as_uuid=True),
        ForeignKey("roles.id"),
        nullable=False,
    )
