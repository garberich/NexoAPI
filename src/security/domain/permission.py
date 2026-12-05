from enum import Enum


class Permission(str, Enum):
    CUSTOMER_READ = "customers:read"
    CUSTOMER_WRITE = "customers:write"
    USER_READ = "users:read"
    USER_WRITE = "users:write"
    ROLE_READ = "roles:read"
    ROLE_WRITE = "roles:write"
    ORDER_READ = "orders:read"
    # Las órdenes son inmutables: este permiso existe para declarar la regla,
    # pero ningún rol puede concederlo.
    ORDER_WRITE = "orders:write"


FORBIDDEN_PERMISSIONS = frozenset({Permission.ORDER_WRITE})
