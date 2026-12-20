from django.contrib.auth import logout
from django.contrib.auth.mixins import AccessMixin, PermissionRequiredMixin
from django.core.exceptions import ImproperlyConfigured

from .permissions import has_any_group, normalize_permissions


class DashboardAccessMixin(PermissionRequiredMixin):
    """
    Layered access control for dashboard views built on Django's
    `PermissionRequiredMixin`:

    1. Anonymous users are redirected to `login_url`.
    2. Inactive authenticated users are logged out and redirected to `login_url`.
    3. Authenticated active users without `permission_required` /
       `required_permissions` receive 403 PermissionDenied.
    """

    login_url = "merchant_login"
    required_permissions = ()
    permission_denied_message = (
        "You do not have the required permission to access this page."
    )

    def get_permission_required(self):
        if self.permission_required:
            return super().get_permission_required()
        perms = normalize_permissions(self.required_permissions)
        if not perms:
            raise ImproperlyConfigured(
                f"{self.__class__.__name__} must set permission_required or required_permissions."
            )
        return perms

    def has_permission(self):
        user = self.request.user
        if user.is_authenticated and not user.is_active:
            logout(self.request)
            self.permission_denied_message = (
                "Your account is disabled. Contact support team."
            )
            return False
        return super().has_permission()

    def handle_no_permission(self):
        if self.request.user.is_authenticated:
            self.raise_exception = True
        return super().handle_no_permission()


class GroupRequiredMixin(AccessMixin):
    """
    CBV mixin built on Django's `AccessMixin` requiring membership in at least
    one group in `required_groups`.
    """

    login_url = "merchant_login"
    required_groups = ()
    permission_denied_message = "You do not have access to this page."

    def get_required_groups(self):
        groups = tuple(g for g in (self.required_groups or ()) if g)
        if not groups:
            raise ImproperlyConfigured(
                f"{self.__class__.__name__} must set required_groups."
            )
        return groups

    def dispatch(self, request, *args, **kwargs):
        required = self.get_required_groups()
        user = request.user
        if not user.is_authenticated:
            return self.handle_no_permission()
        if not (user.is_active and user.is_superuser) and not has_any_group(
            user, required
        ):
            self.raise_exception = True
            return self.handle_no_permission()
        return super().dispatch(request, *args, **kwargs)
