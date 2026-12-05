from fastapi import Depends
from sqlalchemy.orm import Session

from customers.application.create_customer import CreateCustomerUseCase
from customers.application.deactivate_customer import DeactivateCustomerUseCase
from customers.application.get_customer import GetCustomerUseCase
from customers.application.list_customers import ListCustomersUseCase
from customers.application.update_customer import UpdateCustomerUseCase
from customers.domain.customer_repository import CustomerRepository
from customers.infrastructure.sqlalchemy_customer_repository import (
    SqlAlchemyCustomerRepository,
)
from infrastructure.db.dependencies import get_db
from roles.application.create_role import CreateRoleUseCase
from roles.application.delete_role import DeleteRoleUseCase
from roles.application.ensure_default_roles import EnsureDefaultRolesUseCase
from roles.application.get_role import GetRoleUseCase
from roles.application.list_roles import ListRolesUseCase
from roles.application.update_role import UpdateRoleUseCase
from roles.domain.role_repository import RoleRepository
from roles.domain.role_usage_checker import RoleUsageChecker
from roles.infrastructure.sqlalchemy_role_repository import SqlAlchemyRoleRepository
from security.domain.password_hasher import PasswordHasher
from security.infrastructure.pbkdf2_password_hasher import Pbkdf2PasswordHasher
from users.application.authenticate_user import AuthenticateUserUseCase
from users.application.change_user_password import ChangeUserPasswordUseCase
from users.application.change_user_role import ChangeUserRoleUseCase
from users.application.change_user_status import ChangeUserStatusUseCase
from users.application.create_user import CreateUserUseCase
from users.application.get_user import GetUserUseCase
from users.application.update_user import UpdateUserUseCase
from users.domain.role_existence_checker import UserRoleLookup
from users.domain.user_repository import UserRepository
from users.infrastructure.sqlalchemy_role_usage_checker import SqlAlchemyRoleUsageChecker
from users.infrastructure.sqlalchemy_user_repository import SqlAlchemyUserRepository
from roles.infrastructure.sqlalchemy_user_role_lookup import SqlAlchemyUserRoleLookup


def get_user_repository(db: Session = Depends(get_db)) -> UserRepository:
    return SqlAlchemyUserRepository(db)


def get_role_repository(db: Session = Depends(get_db)) -> RoleRepository:
    return SqlAlchemyRoleRepository(db)


def get_customer_repository(db: Session = Depends(get_db)) -> CustomerRepository:
    return SqlAlchemyCustomerRepository(db)


def get_password_hasher() -> PasswordHasher:
    return Pbkdf2PasswordHasher()


def get_user_role_lookup(db: Session = Depends(get_db)) -> UserRoleLookup:
    return SqlAlchemyUserRoleLookup(db)


def get_role_usage_checker(db: Session = Depends(get_db)) -> RoleUsageChecker:
    return SqlAlchemyRoleUsageChecker(db)


# ---------- Customers ----------
def get_create_customer_use_case(
    repository: CustomerRepository = Depends(get_customer_repository),
) -> CreateCustomerUseCase:
    return CreateCustomerUseCase(repository)


def get_get_customer_use_case(
    repository: CustomerRepository = Depends(get_customer_repository),
) -> GetCustomerUseCase:
    return GetCustomerUseCase(repository)


def get_list_customers_use_case(
    repository: CustomerRepository = Depends(get_customer_repository),
) -> ListCustomersUseCase:
    return ListCustomersUseCase(repository)


def get_update_customer_use_case(
    repository: CustomerRepository = Depends(get_customer_repository),
) -> UpdateCustomerUseCase:
    return UpdateCustomerUseCase(repository)


def get_deactivate_customer_use_case(
    repository: CustomerRepository = Depends(get_customer_repository),
) -> DeactivateCustomerUseCase:
    return DeactivateCustomerUseCase(repository)


# ---------- Users ----------
def get_authenticate_user_use_case(
    repository: UserRepository = Depends(get_user_repository),
    password_hasher: PasswordHasher = Depends(get_password_hasher),
) -> AuthenticateUserUseCase:
    return AuthenticateUserUseCase(repository, password_hasher)


def get_create_user_use_case(
    repository: UserRepository = Depends(get_user_repository),
    password_hasher: PasswordHasher = Depends(get_password_hasher),
    role_lookup: UserRoleLookup = Depends(get_user_role_lookup),
) -> CreateUserUseCase:
    return CreateUserUseCase(repository, password_hasher, role_lookup)


def get_update_user_use_case(
    repository: UserRepository = Depends(get_user_repository),
) -> UpdateUserUseCase:
    return UpdateUserUseCase(repository)


def get_get_user_use_case(
    repository: UserRepository = Depends(get_user_repository),
) -> GetUserUseCase:
    return GetUserUseCase(repository)


def get_change_user_status_use_case(
    repository: UserRepository = Depends(get_user_repository),
) -> ChangeUserStatusUseCase:
    return ChangeUserStatusUseCase(repository)


def get_change_user_role_use_case(
    repository: UserRepository = Depends(get_user_repository),
    role_lookup: UserRoleLookup = Depends(get_user_role_lookup),
) -> ChangeUserRoleUseCase:
    return ChangeUserRoleUseCase(repository, role_lookup)


def get_change_user_password_use_case(
    repository: UserRepository = Depends(get_user_repository),
    password_hasher: PasswordHasher = Depends(get_password_hasher),
) -> ChangeUserPasswordUseCase:
    return ChangeUserPasswordUseCase(repository, password_hasher)


# ---------- Roles ----------
def get_create_role_use_case(
    repository: RoleRepository = Depends(get_role_repository),
) -> CreateRoleUseCase:
    return CreateRoleUseCase(repository)


def get_update_role_use_case(
    repository: RoleRepository = Depends(get_role_repository),
) -> UpdateRoleUseCase:
    return UpdateRoleUseCase(repository)


def get_delete_role_use_case(
    repository: RoleRepository = Depends(get_role_repository),
    usage_checker: RoleUsageChecker = Depends(get_role_usage_checker),
) -> DeleteRoleUseCase:
    return DeleteRoleUseCase(repository, usage_checker)


def get_get_role_use_case(
    repository: RoleRepository = Depends(get_role_repository),
) -> GetRoleUseCase:
    return GetRoleUseCase(repository)


def get_list_roles_use_case(
    repository: RoleRepository = Depends(get_role_repository),
) -> ListRolesUseCase:
    return ListRolesUseCase(repository)


def get_ensure_default_roles_use_case(
    repository: RoleRepository = Depends(get_role_repository),
) -> EnsureDefaultRolesUseCase:
    return EnsureDefaultRolesUseCase(repository)
