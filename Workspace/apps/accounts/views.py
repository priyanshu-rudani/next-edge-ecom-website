from django.urls import reverse_lazy
from django.shortcuts import redirect

from allauth.account.views import LoginView

from .auth_settings import DASHBOARD_ACCESS_PERMISSIONS
from .forms import MerchantLoginForm
from .decorators import has_permissions



# Dashboard Views

class MerchantLoginView(LoginView):
    template_name='authentication/merchant_login_form.html'
    form_class = MerchantLoginForm
    success_url = reverse_lazy("dashboard")

    def dispatch(self, request, *args, **kwargs):
        user = request.user

        if user.is_authenticated:
            if has_permissions(user, DASHBOARD_ACCESS_PERMISSIONS):
                return redirect(self.get_success_url())

            return redirect("site_home")

        return super().dispatch(request, *args, **kwargs)


        


