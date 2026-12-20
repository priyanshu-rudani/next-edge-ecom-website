

# defining a custom user model for a project
AUTH_USER_MODEL = "accounts.User"

# The database ID of the current site
SITE_ID = 1


AUTHENTICATION_BACKENDS = [
    # Standard Django authentication
    "django.contrib.auth.backends.ModelBackend",
    'allauth.account.auth_backends.AuthenticationBackend',
]


# Password validation
# https://docs.djangoproject.com/en/6.1/ref/settings/#auth-password-validators

# AUTH_PASSWORD_VALIDATORS = [
#     {
#         'NAME': 'django.contrib.auth.password_validation.UserAttributeSimilarityValidator',
#     },
#     {
#         'NAME': 'django.contrib.auth.password_validation.MinimumLengthValidator',
#     },
#     {
#         'NAME': 'django.contrib.auth.password_validation.CommonPasswordValidator',
#     },
#     {
#         'NAME': 'django.contrib.auth.password_validation.NumericPasswordValidator',
#     },
# ]


# Use named URL patterns rather than hardcoded paths for login URLs
LOGIN_URL = 'account_login'

# Redirect paths after actions
LOGIN_REDIRECT_URL = '/'
LOGOUT_REDIRECT_URL = '/'

ACCOUNT_SIGNUP_FIELDS = ['username*', 'email*', 'password1*', 'password2*']


try:
    from apps.accounts.permission_settings import PermissionCode
    DASHBOARD_ACCESS_PERMISSIONS = (PermissionCode.DASHBOARD_VIEW,)
except ImportError:
    DASHBOARD_ACCESS_PERMISSIONS = ()
    pass
