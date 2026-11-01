from django.contrib.auth.models import AbstractUser
from django.db import models


class User(AbstractUser):
    """User model for the e-commerce application."""
    
    class Role(models.TextChoices):
        CUSTOMER = "customer", "Customer"
        MERCHANT = "merchant", "Merchant"
        ADMIN = "admin", "Administrator"
        STAFF = "staff", "Staff"


    role = models.CharField(
        max_length=20,
        choices=Role.choices,
        default=Role.CUSTOMER,
        db_index=True,
    )

    def save(self, *args, **kwargs):
        self.role = self.resolve_role()
        super().save(*args, **kwargs)

    def resolve_role(self):
        """Derive the effective role from the user's privilege flags."""
        if self.is_superuser:
            return self.Role.ADMIN
        if self.is_staff and self.role == self.Role.CUSTOMER:
            return self.Role.STAFF
        return self.role