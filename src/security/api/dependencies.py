from fastapi import Depends, HTTPException, status
from fastapi.security import HTTPBasic, HTTPBasicCredentials

from infrastructure.di import (
    get_authenticate_user_use_case,
    get_get_role_use_case,
)
from roles.application.get_role import GetRoleUseCase
from security.domain.permission import Permission
from users.application.authenticate_user import AuthenticateUserUseCase
from users.domain.errors import InactiveUserError, InvalidCredentialsError
from users.domain.user import User

security = HTTPBasic(auto_error=False)


def authenticate(
    credentials: HTTPBasicCredentials | None,
    use_case: AuthenticateUserUseCase,
) -> User:
    if credentials is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Authentication required",
            headers={"WWW-Authenticate": "Basic"},
        )

    try:
        return use_case.execute(credentials.username, credentials.password)
    except InvalidCredentialsError as e:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail=str(e),
            headers={"WWW-Authenticate": "Basic"},
        )
    except InactiveUserError as e:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail=str(e),
        )


def ensure_permission(
    user: User,
    permission: Permission,
    get_role: GetRoleUseCase,
) -> None:
    role = get_role.execute(user.role_id)

    if permission not in role.permissions:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Not enough permissions",
        )


def get_current_user(
    credentials: HTTPBasicCredentials | None = Depends(security),
    use_case: AuthenticateUserUseCase = Depends(get_authenticate_user_use_case),
) -> User:
    return authenticate(credentials, use_case)


def require_permission(permission: Permission):
    def dependency(
        user: User = Depends(get_current_user),
        get_role: GetRoleUseCase = Depends(get_get_role_use_case),
    ) -> User:
        ensure_permission(user, permission, get_role)
        return user

    return dependency
