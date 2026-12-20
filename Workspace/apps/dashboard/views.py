from django.views.generic import TemplateView

from apps.accounts.auth_settings import DASHBOARD_ACCESS_PERMISSIONS
from apps.accounts.mixins import DashboardAccessMixin


class MerchantDashboardView(DashboardAccessMixin, TemplateView):
    template_name = "admin/dashboard.html"
    required_permissions = DASHBOARD_ACCESS_PERMISSIONS