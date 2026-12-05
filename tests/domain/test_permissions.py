from security.domain.permission import FORBIDDEN_PERMISSIONS, Permission


def test_orders_cannot_be_modified():
    assert Permission.ORDER_WRITE in FORBIDDEN_PERMISSIONS
    assert Permission.ORDER_READ not in FORBIDDEN_PERMISSIONS
