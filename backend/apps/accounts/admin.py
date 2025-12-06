from django.contrib import admin

from .models import Account


@admin.register(Account)
class AccountAdmin(admin.ModelAdmin):
    list_display = ("username", "email", "is_staff", "is_active", "last_login")
    search_fields = ("username", "email")
    list_filter = ("is_staff", "is_active", "is_superuser")
