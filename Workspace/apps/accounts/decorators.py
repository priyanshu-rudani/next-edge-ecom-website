
from functools import wraps

from django.contrib.auth.views import redirect_to_login
from django.core.exceptions import PermissionDenied
from django.urls import reverse



# Function that return true if user has following role
def has_role(user, allowed_roles):
    """True if the user is active and has an allowed role, or is a superuser."""
    return (
        user.is_active
        and (user.is_superuser or getattr(user, "role", None) in allowed_roles)
    )


def role_required(*roles, login_url_name="merchant_login"):
    """
    Anonymous users are redirected to the named login URL (default: merchant_login),
    with ?next= set to the requested page.
    Authenticated users without one of `roles` get a 403.

    Usage:
        @role_required("merchant", "manager")
        def dashboard(request): ...

        @role_required("merchant", login_url_name="admin_login")
        def admin_reports(request): ...
    """
    if not roles:
        raise ValueError("role_required needs at least one role.")
    allowed = frozenset(roles)

    def decorator(view_func):
        @wraps(view_func)
        def wrapper(request, *args, **kwargs):
            if not request.user.is_authenticated:
                return redirect_to_login(
                    request.get_full_path(),
                    login_url=reverse(login_url_name),
                )
            if not has_role(request.user, allowed):
                raise PermissionDenied
            return view_func(request, *args, **kwargs)
        return wrapper

    return decorator