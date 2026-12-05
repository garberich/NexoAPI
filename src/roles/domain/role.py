from dataclasses import dataclass
from uuid import UUID, uuid4

from security.domain.permission import FORBIDDEN_PERMISSIONS, Permission

from .errors import InvalidRoleError


@dataclass
class Role:
    id: UUID
    name: str
    description: str
    permissions: set[Permission]

    @staticmethod
    def create(
        name: str,
        description: str,
        permissions: set[Permission] | list[Permission],
    ) -> "Role":
        Role._validate_name(name)

        return Role(
            id=uuid4(),
            name=name,
            description=description or "",
            permissions=Role._validate_permissions(permissions),
        )

    def update(
        self,
        name: str,
        description: str,
        permissions: set[Permission] | list[Permission],
    ) -> None:
        Role._validate_name(name)

        self.name = name
        self.description = description or ""
        self.permissions = Role._validate_permissions(permissions)

    @staticmethod
    def _validate_name(name: str) -> None:
        if not name:
            raise InvalidRoleError("Role name is required")

    @staticmethod
    def _validate_permissions(
        permissions: set[Permission] | list[Permission],
    ) -> set[Permission]:
        result: set[Permission] = set()

        for permission in permissions:
            try:
                permission = Permission(permission)
            except ValueError as exc:
                raise InvalidRoleError(f"Invalid permission: {permission}") from exc

            if permission in FORBIDDEN_PERMISSIONS:
                raise InvalidRoleError(
                    f"Permission {permission.value} cannot be assigned to a role"
                )

            result.add(permission)

        return result
