
from django.views.generic import TemplateView

from apps.accounts.mixins import DashboardAccessMixin


class MerchantDashboardView(DashboardAccessMixin, TemplateView):
    template_name = "dashboard/dashboard.html"
    allowed_roles = {"merchant", "staff", "admin"}
    required_permissions = ("",)