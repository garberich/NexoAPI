class UserAlreadyExistsError(Exception):
    pass


class InvalidUserError(ValueError):
    pass


class UserNotFoundError(Exception):
    pass


class InvalidCredentialsError(ValueError):
    pass


class InactiveUserError(Exception):
    pass


class AdminRoleMissingError(Exception):
    pass
