
from django.contrib import admin
from django.contrib.auth import get_user_model
from django.contrib.auth.admin import UserAdmin

User = get_user_model()


@admin.register(User)
class CustomUserAdmin(UserAdmin): 
    # Fields displayed in the user list
    list_display = (
        "id",
        "username",
        "email",
        "first_name",
        "last_name",
        "role",
        "is_staff",
        "is_active",
        "is_superuser",
        "last_login",
        "date_joined",
    )

    # Fields available for searching
    search_fields = (
        "username",
        "email",
        "first_name",
        "last_name",
    )

    # Filters displayed in the sidebar
    list_filter = (
        "role",
        "is_staff",
        "is_active",
        "is_superuser",
        "groups",
        "date_joined",
    )

    # Default ordering
    ordering = ("-date_joined",)

    # Number of records per page
    list_per_page = 25

    # Enable horizontal selection for many-to-many fields
    filter_horizontal = (
        "groups",
        "user_permissions",
    )


