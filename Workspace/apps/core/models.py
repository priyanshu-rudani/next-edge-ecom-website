from django.conf import settings
from django.core.exceptions import ValidationError
from django.db import models
from django.utils.text import slugify


class TimeStampedModel(models.Model):
    """Abstract base model providing creation and update timestamps."""

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        abstract = True


class SiteSettingGroup(TimeStampedModel):
    """Logical group for organizing and scaling site settings."""

    name = models.CharField(
        max_length=100,
        unique=True,
    )
    slug = models.SlugField(
        max_length=100,
        unique=True,
    )
    description = models.TextField(
        blank=True,
        default="",
    )
    parent = models.ForeignKey(
        "self",
        on_delete=models.CASCADE,
        null=True,
        blank=True,
        related_name="children",
    )
    display_order = models.PositiveIntegerField(default=0)
    is_active = models.BooleanField(default=True)

    class Meta:
        verbose_name = "Site Setting Group"
        verbose_name_plural = "Site Setting Groups"
        ordering = ["display_order", "name"]
        indexes = [
            models.Index(
                fields=["is_active", "display_order"],
                name="core_ssgroup_active_order_idx",
            ),
            models.Index(
                fields=["parent", "is_active", "display_order"],
                name="core_ssgrp_parent_act_ord_idx",
            ),
        ]
        constraints = [
            models.CheckConstraint(
                condition=(
                    models.Q(parent__isnull=True) | ~models.Q(parent=models.F("id"))
                ),
                name="core_ssgroup_no_self_parent",
            ),
        ]

    def __str__(self):
        return self.name

    def clean(self):
        super().clean()
        if self.pk and self.parent_id == self.pk:
            raise ValidationError({"parent": "A group cannot be its own parent."})

    def save(self, *args, **kwargs):
        if not self.slug:
            self.slug = slugify(self.name)
        super().save(*args, **kwargs)


class SiteSetting(TimeStampedModel):
    """Normalized key-value configuration setting for the site."""

    class ValueType(models.TextChoices):
        STRING = "string", "String"
        INTEGER = "integer", "Integer"
        FLOAT = "float", "Float"
        BOOLEAN = "boolean", "Boolean"
        JSON = "json", "JSON"
        SECRET = "secret", "Secret"

    _TYPE_VALIDATORS = {
        ValueType.STRING: (str,),
        ValueType.SECRET: (str,),
        ValueType.INTEGER: (int,),
        ValueType.FLOAT: (int, float),
        ValueType.BOOLEAN: (bool,),
        ValueType.JSON: (dict, list, str, int, float, bool),
    }

    group = models.ForeignKey(
        SiteSettingGroup,
        on_delete=models.PROTECT,
        null=True,
        blank=True,
        related_name="settings",
    )
    key = models.CharField(
        max_length=150,
        unique=True,
    )
    label = models.CharField(
        max_length=150,
        blank=True,
        default="",
    )
    description = models.TextField(
        blank=True,
        default="",
    )
    value_type = models.CharField(
        max_length=20,
        choices=ValueType.choices,
        default=ValueType.STRING,
    )
    value = models.JSONField(
        null=True,
        blank=True,
    )
    default_value = models.JSONField(
        null=True,
        blank=True,
    )
    is_public = models.BooleanField(default=False)
    is_editable = models.BooleanField(default=True)
    is_sensitive = models.BooleanField(default=False)
    is_active = models.BooleanField(default=True)
    display_order = models.PositiveIntegerField(default=0)
    created_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="created_site_settings",
    )
    updated_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="updated_site_settings",
    )

    class Meta:
        verbose_name = "Site Setting"
        verbose_name_plural = "Site Settings"
        ordering = ["display_order", "key"]
        indexes = [
            models.Index(
                fields=["group", "is_active", "display_order"],
                name="core_ss_grp_active_ord_idx",
            ),
            models.Index(
                fields=["is_public", "is_active"],
                name="core_ss_public_active_idx",
            ),
            models.Index(
                fields=["value_type", "is_active"],
                name="core_ss_type_active_idx",
            ),
            models.Index(
                fields=["label"],
                name="core_ss_label_idx",
            ),
            models.Index(
                fields=["-updated_at"],
                name="core_ss_updated_at_idx",
            ),
        ]
        constraints = [
            models.CheckConstraint(
                condition=~models.Q(is_public=True, is_sensitive=True),
                name="core_ss_not_public_and_sensitive",
            ),
        ]

    def __str__(self):
        return self.key

    def get_effective_value(self):
        """Return the configured value, falling back to default_value when unset."""
        return self.value if self.value is not None else self.default_value

    def clean(self):
        super().clean()
        self.key = self.key.strip()
        if not self.key or any(ch.isspace() for ch in self.key):
            raise ValidationError(
                {"key": "Key must be non-empty and contain no whitespace."}
            )

        if self.is_public and self.is_sensitive:
            raise ValidationError(
                "A sensitive setting cannot be marked as public."
            )

        self._validate_typed_value("value", self.value)
        self._validate_typed_value("default_value", self.default_value)

    def _validate_typed_value(self, field_name, val):
        if val is None:
            return
        expected = self._TYPE_VALIDATORS.get(self.value_type)
        if not expected:
            return
        # bool is a subclass of int in Python; reject booleans for numeric types.
        is_bool_for_number = (
            self.value_type in (self.ValueType.INTEGER, self.ValueType.FLOAT)
            and isinstance(val, bool)
        )
        if is_bool_for_number or not isinstance(val, expected):
            raise ValidationError(
                {
                    field_name: (
                        f"Value for type '{self.value_type}' is invalid."
                    )
                }
            )
