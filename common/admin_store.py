# Простое in-memory хранилище админов группы

from typing import Set

_group_admins: Set[int] = set()


def set_group_admins(admin_ids: set[int]) -> None:
    global _group_admins
    _group_admins = admin_ids


def get_group_admins() -> set[int]:
    return _group_admins

