from __future__ import annotations

from collections.abc import Iterable

from django.contrib.auth.models import Group, Permission
from django.core.exceptions import PermissionDenied

from .permission_settings import (
    CUSTOM_GROUPS,
    CUSTOM_PERMISSIONS,
    GroupSpec,
    GroupName,
    PermissionCode,
    PermissionSpec,
)

__all__ = [
    "CUSTOM_GROUPS",
    "CUSTOM_PERMISSIONS",
    "GroupSpec",
    "GroupName",
    "PermissionCode",
    "PermissionSpec",
    "get_group_permissions",
    "get_permission_object",
    "get_user_group_names",
    "get_user_permissions",
    "has_all_permissions",
    "has_any_group",
    "has_any_permission",
    "has_group",
    "has_permission",
    "has_permissions",
    "is_active_authenticated",
    "normalize_permissions",
    "parse_permission",
    "require_permissions",
    "validate_permissions_exist",
]


def normalize_permissions(permissions: str | Iterable[str] | None) -> tuple[str, ...]:
    """Normalize a single permission string or iterable into a deduplicated tuple."""
    if not permissions:
        return ()
    raw_items = (permissions,) if isinstance(permissions, str) else permissions
    seen: dict[str, None] = {}
    for item in raw_items:
        if item:
            cleaned = str(item).strip()
            if cleaned:
                seen.setdefault(cleaned, None)
    return tuple(seen.keys())


def parse_permission(permission: str) -> tuple[str, str]:
    """Split and validate a `'app_label.codename'` permission string."""
    if not isinstance(permission, str) or "." not in permission:
        raise ValueError(
            f"Invalid permission format {permission!r}; expected 'app_label.codename'."
        )
    app_label, codename = permission.split(".", 1)
    app_label = app_label.strip()
    codename = codename.strip()
    if not app_label or not codename or "." in codename:
        raise ValueError(
            f"Invalid permission format {permission!r}; expected 'app_label.codename'."
        )
    return app_label, codename


def is_active_authenticated(user) -> bool:
    """Return True if `user` is non-null, authenticated, and active."""
    return bool(user and user.is_authenticated and user.is_active)


def get_permission_object(permission: str) -> Permission | None:
    """Fetch a Django `Permission` instance by `'app_label.codename'`, or None."""
    app_label, codename = parse_permission(permission)
    return (
        Permission.objects.select_related("content_type")
        .filter(content_type__app_label=app_label, codename=codename)
        .first()
    )


def get_user_permissions(
    user,
    *,
    include_groups: bool = True,
    app_label: str | None = None,
) -> set[str]:
    """
    Read all `'app_label.codename'` permissions held by an active authenticated user.
    Delegates to Django's `user.get_all_permissions()` or `user.get_user_permissions()`.
    """
    if not is_active_authenticated(user):
        return set()
    perms = (
        user.get_all_permissions()
        if include_groups
        else user.get_user_permissions()
    )
    if app_label:
        prefix = f"{app_label}."
        return {p for p in perms if p.startswith(prefix)}
    return set(perms)


def get_user_group_names(user) -> set[str]:
    """Return the set of Django `Group` names for an active authenticated user."""
    if not is_active_authenticated(user):
        return set()
    return set(user.groups.values_list("name", flat=True))


def get_group_permissions(group: Group | str) -> set[str]:
    """
    Read all `'app_label.codename'` permissions assigned to a Django `Group`
    (by `Group` instance or group name).
    """
    if isinstance(group, str):
        group_obj = Group.objects.filter(name=group).first()
        if group_obj is None:
            return set()
    elif isinstance(group, Group):
        group_obj = group
    else:
        raise TypeError(f"Expected Group or str, got {type(group).__name__}.")

    rows = group_obj.permissions.select_related("content_type").values_list(
        "content_type__app_label", "codename"
    )
    return {f"{app_label}.{codename}" for app_label, codename in rows}


def has_permission(user, permission: str, obj=None) -> bool:
    """Return True if `user` is active, authenticated, and holds `permission`."""
    if not permission or not is_active_authenticated(user):
        return False
    return bool(user.has_perm(permission, obj=obj))


def has_all_permissions(
    user,
    permissions: str | Iterable[str] | None,
    obj=None,
) -> bool:
    """Return True if `user` is active, authenticated, and holds every permission."""
    perms = normalize_permissions(permissions)
    if not perms or not is_active_authenticated(user):
        return False
    return bool(user.has_perms(perms, obj=obj))


def has_permissions(user, required_permissions) -> bool:
    """Backward-compatible alias for `has_all_permissions`."""
    return has_all_permissions(user, required_permissions)


def has_any_permission(
    user,
    permissions: str | Iterable[str] | None,
    obj=None,
) -> bool:
    """Return True if `user` is active, authenticated, and holds at least one permission."""
    perms = normalize_permissions(permissions)
    if not perms or not is_active_authenticated(user):
        return False
    return any(user.has_perm(perm, obj=obj) for perm in perms)


def has_group(user, group: Group | str) -> bool:
    """Return True if `user` is active, authenticated, and belongs to `group`."""
    if not is_active_authenticated(user):
        return False
    if isinstance(group, Group):
        return user.groups.filter(pk=group.pk).exists()
    if isinstance(group, str):
        return user.groups.filter(name=group).exists()
    raise TypeError(f"Expected Group or str, got {type(group).__name__}.")


def has_any_group(user, groups: str | Iterable[Group | str] | None) -> bool:
    """Return True if `user` is active, authenticated, and belongs to any of `groups`."""
    if not groups or not is_active_authenticated(user):
        return False
    items = (groups,) if isinstance(groups, (str, Group)) else tuple(groups)
    names = [g.name if isinstance(g, Group) else str(g) for g in items if g]
    if not names:
        return False
    return user.groups.filter(name__in=names).exists()


def require_permissions(
    user,
    permissions: str | Iterable[str] | None,
    *,
    require_all: bool = True,
    obj=None,
    message: str | None = None,
) -> None:
    """Validate permissions for `user` and raise Django's `PermissionDenied` on failure."""
    allowed = (
        has_all_permissions(user, permissions, obj=obj)
        if require_all
        else has_any_permission(user, permissions, obj=obj)
    )
    if not allowed:
        raise PermissionDenied(
            message or "You do not have permission to perform this action."
        )


def validate_permissions_exist(permissions: str | Iterable[str] | None) -> list[str]:
    """
    Verify that every `'app_label.codename'` in `permissions` exists in the database.
    Returns a sorted list of missing permission codes (empty if all exist).
    """
    perms = normalize_permissions(permissions)
    if not perms:
        return []
    parsed = {perm: parse_permission(perm) for perm in perms}
    app_labels = {app_label for app_label, _ in parsed.values()}
    existing = set(
        Permission.objects.filter(content_type__app_label__in=app_labels).values_list(
            "content_type__app_label", "codename"
        )
    )
    return sorted(perm for perm, pair in parsed.items() if pair not in existing)
