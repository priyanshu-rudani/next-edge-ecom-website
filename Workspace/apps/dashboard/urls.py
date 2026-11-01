from . import views
from django.urls import path

urlpatterns = [
    path("", views.MerchantDashboardView.as_view(), name="dashboard"),

]