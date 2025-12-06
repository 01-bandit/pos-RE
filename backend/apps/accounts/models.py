"""Domain models for user and staff accounts."""

from django.contrib.auth.models import AbstractUser
from django.db import models


class Account(AbstractUser):
    """Custom user model to extend for POS roles and profile data."""

    class Meta:
        verbose_name = "Account"
        verbose_name_plural = "Accounts"
