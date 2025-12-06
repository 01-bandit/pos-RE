"""Django admin configuration for common app."""

from django.contrib import admin
from .models import AuditLog


@admin.register(AuditLog)
class AuditLogAdmin(admin.ModelAdmin):
    """Admin interface for audit logs."""
    
    list_display = ["id", "action", "entity", "entity_id", "actor", "created_at"]
    list_filter = ["action", "entity", "created_at"]
    search_fields = ["action", "entity", "entity_id", "actor__username"]
    readonly_fields = ["actor", "action", "entity", "entity_id", "metadata", "created_at"]
    date_hierarchy = "created_at"
    ordering = ["-created_at"]
    
    def has_add_permission(self, request):
        """Audit logs should not be manually added."""
        return False
    
    def has_delete_permission(self, request, obj=None):
        """Audit logs should not be deleted."""
        return False
