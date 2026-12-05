from security.domain.permission import Permission

DEFAULT_ROLES: dict[str, set[Permission]] = {
    "ADMIN": {
        Permission.CUSTOMER_READ,
        Permission.CUSTOMER_WRITE,
        Permission.USER_READ,
        Permission.USER_WRITE,
        Permission.ROLE_READ,
        Permission.ROLE_WRITE,
        Permission.ORDER_READ,
    },
    "OPERATOR": {
        Permission.CUSTOMER_READ,
        Permission.CUSTOMER_WRITE,
        Permission.ORDER_READ,
    },
    "VIEWER": {
        Permission.CUSTOMER_READ,
        Permission.ORDER_READ,
    },
}
