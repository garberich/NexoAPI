class RoleAlreadyExistsError(Exception):
    pass


class InvalidRoleError(ValueError):
    pass


class RoleNotFoundError(Exception):
    pass


class RoleInUseError(Exception):
    pass
