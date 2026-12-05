from uuid import UUID

from pydantic import BaseModel, EmailStr

from users.domain.user_status import UserStatus


class CreateUserRequest(BaseModel):
    username: str
    password: str
    email: EmailStr
    name: str
    role_id: UUID | None = None


class UpdateUserRequest(BaseModel):
    username: str
    email: EmailStr
    name: str


class ChangeStatusRequest(BaseModel):
    status: UserStatus


class ChangeRoleRequest(BaseModel):
    role_id: UUID


class ChangePasswordRequest(BaseModel):
    current_password: str
    new_password: str


class UserResponse(BaseModel):
    id: UUID
    username: str
    email: str
    name: str
    status: UserStatus
    role_id: UUID
