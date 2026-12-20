from dataclasses import dataclass


@dataclass(frozen=True, slots=True)
class PermissionSpec:
    """Declarative specification for a Django auth Permission."""

    app_label: str
    codename: str
    name: str
    model: str = ""

    @property
    def content_type_model(self) -> str:
        return (self.model or self.app_label).lower()

    @property
    def code(self) -> str:
        return f"{self.app_label}.{self.codename}"


@dataclass(frozen=True, slots=True)
class GroupSpec:
    """Declarative specification for a Django auth Group and its permissions."""

    name: str
    permissions: tuple[str, ...] = ()


class PermissionCode:
    """Canonical permission codes (`app_label.codename`) used across the project."""

    DASHBOARD_VIEW = "dashboard.view_dashboard"
    DASHBOARD_MANAGE = "dashboard.manage_dashboard"
    CORE_MANAGE_SITE_SETTINGS = "core.manage_site_settings"
    VIEW_SENSITIVE_SETTINGS = "core.view_sensitive_settings"


class GroupName:
    """Canonical Django Group names used across the project."""

    CUSTOMER = "Customer"
    STORE_MANAGER = "Store Manager"
    STORE_ADMIN = "Store Admin"
    STORE_STAFF = "Store Staff"


CUSTOM_PERMISSIONS: tuple[PermissionSpec, ...] = (
    PermissionSpec(
        app_label="dashboard",
        codename="view_dashboard",
        name="Can view merchant dashboard",
    ),
    PermissionSpec(
        app_label="dashboard",
        codename="manage_dashboard",
        name="Can manage merchant dashboard settings",
    ),
    PermissionSpec(
        app_label="core",
        codename="manage_site_settings",
        name="Can manage site settings",
        model="sitesetting",
    ),
    PermissionSpec(
        app_label="core",
        codename="view_sensitive_settings",
        name="Can view sensitive settings",
        model="sitesetting",
    ),
)


CUSTOM_GROUPS: tuple[GroupSpec, ...] = (
    GroupSpec(
        name=GroupName.CUSTOMER,
        permissions=(),
    ),
    GroupSpec(
        name=GroupName.STORE_STAFF,
        permissions=(PermissionCode.DASHBOARD_VIEW,),
    ),
    GroupSpec(
        name=GroupName.STORE_MANAGER,
        permissions=(
            PermissionCode.DASHBOARD_VIEW,
            PermissionCode.DASHBOARD_MANAGE,
            PermissionCode.CORE_MANAGE_SITE_SETTINGS,
        ),
    ),
    GroupSpec(
        name=GroupName.STORE_ADMIN,
        permissions=(
            PermissionCode.DASHBOARD_VIEW,
            PermissionCode.DASHBOARD_MANAGE,
            PermissionCode.CORE_MANAGE_SITE_SETTINGS,
            PermissionCode.VIEW_SENSITIVE_SETTINGS,
        ),
    ),
)
