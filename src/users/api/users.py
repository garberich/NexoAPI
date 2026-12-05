from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.security import HTTPBasicCredentials

from infrastructure.di import (
    get_authenticate_user_use_case,
    get_change_user_password_use_case,
    get_change_user_role_use_case,
    get_change_user_status_use_case,
    get_create_user_use_case,
    get_get_role_use_case,
    get_get_user_use_case,
    get_update_user_use_case,
    get_user_repository,
)
from roles.application.get_role import GetRoleUseCase
from security.api.dependencies import (
    authenticate,
    ensure_permission,
    require_permission,
    security,
)
from security.domain.permission import Permission
from users.application.authenticate_user import AuthenticateUserUseCase
from users.application.change_user_password import ChangeUserPasswordUseCase
from users.application.change_user_role import ChangeUserRoleUseCase
from users.application.change_user_status import ChangeUserStatusUseCase
from users.application.create_user import CreateUserUseCase
from users.application.get_user import GetUserUseCase
from users.application.update_user import UpdateUserUseCase
from users.domain.errors import (
    AdminRoleMissingError,
    InvalidCredentialsError,
    InvalidUserError,
    UserAlreadyExistsError,
    UserNotFoundError,
)
from users.domain.user import User
from users.domain.user_repository import UserRepository
from users.schemas.user import (
    ChangePasswordRequest,
    ChangeRoleRequest,
    ChangeStatusRequest,
    CreateUserRequest,
    UpdateUserRequest,
    UserResponse,
)

router = APIRouter()


def _to_response(user: User) -> UserResponse:
    return UserResponse(
        id=user.id,
        username=user.username,
        email=user.email,
        name=user.name,
        status=user.status,
        role_id=user.role_id,
    )


@router.post("/", response_model=UserResponse, status_code=status.HTTP_201_CREATED)
def create_user(
    data: CreateUserRequest,
    credentials: HTTPBasicCredentials | None = Depends(security),
    repository: UserRepository = Depends(get_user_repository),
    authenticate_use_case: AuthenticateUserUseCase = Depends(
        get_authenticate_user_use_case
    ),
    get_role: GetRoleUseCase = Depends(get_get_role_use_case),
    use_case: CreateUserUseCase = Depends(get_create_user_use_case),
):
    # El primer usuario se crea sin autenticación y recibe el rol ADMIN.
    if repository.count() > 0:
        current_user = authenticate(credentials, authenticate_use_case)
        ensure_permission(current_user, Permission.USER_WRITE, get_role)

    try:
        return _to_response(
            use_case.execute(
                username=data.username,
                password=data.password,
                email=data.email,
                name=data.name,
                role_id=data.role_id,
            )
        )
    except (UserAlreadyExistsError, InvalidUserError, AdminRoleMissingError) as e:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(e))


@router.get("/{user_id}", response_model=UserResponse)
def get_user(
    user_id: UUID,
    use_case: GetUserUseCase = Depends(get_get_user_use_case),
    _current_user: User = Depends(require_permission(Permission.USER_READ)),
):
    try:
        return _to_response(use_case.execute(user_id))
    except UserNotFoundError as e:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(e))


@router.put("/{user_id}", response_model=UserResponse)
def update_user(
    user_id: UUID,
    data: UpdateUserRequest,
    use_case: UpdateUserUseCase = Depends(get_update_user_use_case),
    _current_user: User = Depends(require_permission(Permission.USER_WRITE)),
):
    try:
        return _to_response(
            use_case.execute(
                user_id=user_id,
                username=data.username,
                email=data.email,
                name=data.name,
            )
        )
    except UserNotFoundError as e:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(e))
    except (UserAlreadyExistsError, InvalidUserError) as e:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(e))


@router.patch("/{user_id}/status", response_model=UserResponse)
def change_user_status(
    user_id: UUID,
    data: ChangeStatusRequest,
    use_case: ChangeUserStatusUseCase = Depends(get_change_user_status_use_case),
    _current_user: User = Depends(require_permission(Permission.USER_WRITE)),
):
    try:
        return _to_response(use_case.execute(user_id, data.status))
    except UserNotFoundError as e:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(e))
    except InvalidUserError as e:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(e))


@router.patch("/{user_id}/role", response_model=UserResponse)
def change_user_role(
    user_id: UUID,
    data: ChangeRoleRequest,
    use_case: ChangeUserRoleUseCase = Depends(get_change_user_role_use_case),
    _current_user: User = Depends(require_permission(Permission.USER_WRITE)),
):
    try:
        return _to_response(use_case.execute(user_id, data.role_id))
    except UserNotFoundError as e:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(e))
    except InvalidUserError as e:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(e))


@router.patch("/{user_id}/password", response_model=UserResponse)
def change_user_password(
    user_id: UUID,
    data: ChangePasswordRequest,
    use_case: ChangeUserPasswordUseCase = Depends(get_change_user_password_use_case),
    _current_user: User = Depends(require_permission(Permission.USER_WRITE)),
):
    try:
        user = use_case.execute(
            user_id=user_id,
            current_password=data.current_password,
            new_password=data.new_password,
        )
        return _to_response(user)
    except UserNotFoundError as e:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(e))
    except InvalidCredentialsError as e:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(e))
    except InvalidUserError as e:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(e))
