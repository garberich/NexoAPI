from uuid import uuid4

import pytest

from roles.domain.role import Role
from security.domain.permission import Permission


def test_create_role_with_permissions():
    role = Role.create(
        name="Manager",
        description="Can manage customers",
        permissions=[Permission.CUSTOMER_READ, Permission.CUSTOMER_WRITE],
    )

    assert role.id is not None
    assert role.name == "Manager"
    assert role.description == "Can manage customers"
    assert role.permissions == {Permission.CUSTOMER_READ, Permission.CUSTOMER_WRITE}


def test_create_role_without_name():
    with pytest.raises(ValueError):
        Role.create(name="", description="No name", permissions=[])


def test_update_role():
    role = Role.create(
        name="Old",
        description="Old description",
        permissions=[Permission.CUSTOMER_READ],
    )
    role.update(
        name="New",
        description="New description",
        permissions=[Permission.USER_READ, Permission.USER_WRITE],
    )

    assert role.name == "New"
    assert role.description == "New description"
    assert role.permissions == {Permission.USER_READ, Permission.USER_WRITE}


def test_role_cannot_grant_order_write():
    with pytest.raises(ValueError):
        Role.create(
            name="Invalid",
            description="Should not be allowed",
            permissions=[Permission.ORDER_WRITE],
        )


def test_role_rejects_unknown_permission():
    with pytest.raises(ValueError):
        Role.create(
            name="Invalid",
            description="Unknown permission",
            permissions=["unknown:permission"],
        )
