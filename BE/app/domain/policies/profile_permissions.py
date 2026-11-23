"""Quyền tự quản lý hồ sơ và các khả năng theo vai trò."""


def permissions_for(role: str) -> list[str]:
    allowed = ["profile:read", "profile:write", "password:change"]
    if role == "ADMIN":
        allowed += [
            "users:read",
            "users:manage",
            "customers:read:all",
            "customers:manage:all",
            "orders:read:all",
            "orders:manage:all",
            "warehouses:manage",
            "warehouses:read:all",
            "packages:manage",
            "packages:read:all",
            "payments:read:all",
            "payments:manage",
            "reports:orders",
            "reports:warehouses",
            "reports:payments",
        ]
    elif role == "SALE":
        allowed += [
            "customers:read:assigned",
            "customers:manage:assigned",
            "orders:read:assigned",
            "orders:manage:assigned",
            "packages:read:assigned",
            "warehouses:read:related",
            "payments:read:assigned",
        ]
    elif role == "ACCOUNTANT":
        allowed += [
            "orders:read:all",
            "payments:read:all",
            "payments:manage",
            "reports:orders",
            "reports:payments",
        ]
    elif role == "WAREHOUSE":
        allowed += [
            "orders:read:all",
            "warehouses:read:all",
            "packages:read:all",
            "packages:manage",
            "reports:orders",
            "reports:warehouses",
        ]
    if role == "CUSTOMER":
        allowed += [
            "customers:read:own",
            "orders:read:own",
            "packages:read:own",
            "warehouses:read:related",
            "payments:read:own",
        ]
    return allowed
