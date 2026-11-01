from django.urls import path, include
from .views import MerchantLoginView


urlpatterns = [
    # User Urls
    path('accounts/', include('allauth.urls')),

    # Dashboard Urls
    path("merchant/login/", MerchantLoginView.as_view(), name="merchant_login"),

]

