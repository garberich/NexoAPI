from uuid import UUID

from pydantic import BaseModel

from security.domain.permission import Permission


class RoleRequest(BaseModel):
    name: str
    description: str
    permissions: list[Permission]


class RoleResponse(BaseModel):
    id: UUID
    name: str
    description: str
    permissions: list[Permission]
