from functools import wraps

from django.contrib.auth.decorators import (
    login_required,
    permission_required as django_permission_required,
)
from django.core.exceptions import PermissionDenied
from django.urls import reverse_lazy

from .permissions import has_any_group, has_permissions, normalize_permissions

__all__ = [
    "group_required",
    "has_permissions",
    "permission_required",
]


def permission_required(*permissions, login_url_name="merchant_login"):
    """
    View decorator reusing Django's `login_required` and `permission_required`.

    - Anonymous users are redirected to `login_url_name` with `?next=`.
    - Authenticated users missing any required permission receive 403 PermissionDenied.
    """
    required = normalize_permissions(permissions)
    if not required:
        raise ValueError("permission_required needs at least one permission.")

    login_decorator = login_required(login_url=reverse_lazy(login_url_name))
    perm_decorator = django_permission_required(required, raise_exception=True)

    def decorator(view_func):
        return login_decorator(perm_decorator(view_func))

    return decorator


def group_required(*groups, login_url_name="merchant_login"):
    """
    View decorator reusing Django's `login_required` to require membership
    in at least one of `groups`.

    - Anonymous users are redirected to `login_url_name` with `?next=`.
    - Authenticated users outside `groups` receive 403 PermissionDenied.
    """
    required_groups = tuple(g for g in groups if g)
    if not required_groups:
        raise ValueError("group_required needs at least one group.")

    login_decorator = login_required(login_url=reverse_lazy(login_url_name))

    def decorator(view_func):
        @wraps(view_func)
        def wrapper(request, *args, **kwargs):
            user = request.user
            if not (user.is_active and user.is_superuser) and not has_any_group(
                user, required_groups
            ):
                raise PermissionDenied
            return view_func(request, *args, **kwargs)

        return login_decorator(wrapper)

    return decorator
