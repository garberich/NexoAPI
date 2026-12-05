from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, status

from infrastructure.di import (
    get_create_role_use_case,
    get_delete_role_use_case,
    get_get_role_use_case,
    get_list_roles_use_case,
    get_update_role_use_case,
)
from roles.application.create_role import CreateRoleUseCase
from roles.application.delete_role import DeleteRoleUseCase
from roles.application.get_role import GetRoleUseCase
from roles.application.list_roles import ListRolesUseCase
from roles.application.update_role import UpdateRoleUseCase
from roles.domain.errors import (
    InvalidRoleError,
    RoleAlreadyExistsError,
    RoleInUseError,
    RoleNotFoundError,
)
from roles.domain.role import Role
from roles.schemas.role import RoleRequest, RoleResponse
from security.api.dependencies import require_permission
from security.domain.permission import Permission
from users.domain.user import User

router = APIRouter()


def _to_response(role: Role) -> RoleResponse:
    return RoleResponse(
        id=role.id,
        name=role.name,
        description=role.description,
        permissions=sorted(role.permissions, key=lambda permission: permission.value),
    )


@router.post("/", response_model=RoleResponse, status_code=status.HTTP_201_CREATED)
def create_role(
    data: RoleRequest,
    use_case: CreateRoleUseCase = Depends(get_create_role_use_case),
    _current_user: User = Depends(require_permission(Permission.ROLE_WRITE)),
):
    try:
        return _to_response(
            use_case.execute(
                name=data.name,
                description=data.description,
                permissions=data.permissions,
            )
        )
    except RoleAlreadyExistsError as e:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(e))
    except InvalidRoleError as e:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(e))


@router.get("/", response_model=list[RoleResponse])
def list_roles(
    use_case: ListRolesUseCase = Depends(get_list_roles_use_case),
    _current_user: User = Depends(require_permission(Permission.ROLE_READ)),
):
    return [_to_response(role) for role in use_case.execute()]


@router.get("/{role_id}", response_model=RoleResponse)
def get_role(
    role_id: UUID,
    use_case: GetRoleUseCase = Depends(get_get_role_use_case),
    _current_user: User = Depends(require_permission(Permission.ROLE_READ)),
):
    try:
        return _to_response(use_case.execute(role_id))
    except RoleNotFoundError as e:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(e))


@router.put("/{role_id}", response_model=RoleResponse)
def update_role(
    role_id: UUID,
    data: RoleRequest,
    use_case: UpdateRoleUseCase = Depends(get_update_role_use_case),
    _current_user: User = Depends(require_permission(Permission.ROLE_WRITE)),
):
    try:
        return _to_response(
            use_case.execute(
                role_id=role_id,
                name=data.name,
                description=data.description,
                permissions=data.permissions,
            )
        )
    except RoleNotFoundError as e:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(e))
    except RoleAlreadyExistsError as e:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(e))
    except InvalidRoleError as e:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(e))


@router.delete("/{role_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_role(
    role_id: UUID,
    use_case: DeleteRoleUseCase = Depends(get_delete_role_use_case),
    _current_user: User = Depends(require_permission(Permission.ROLE_WRITE)),
):
    try:
        use_case.execute(role_id)
    except RoleNotFoundError as e:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(e))
    except RoleInUseError as e:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(e))
