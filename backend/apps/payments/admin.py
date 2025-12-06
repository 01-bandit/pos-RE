from django.contrib import admin

from .models import Payment


@admin.register(Payment)
class PaymentAdmin(admin.ModelAdmin):
    list_display = (
        "id",
        "sale",
        "method",
        "amount",
        "captured_at",
        "captured_by",
    )
    list_filter = ("method",)
    search_fields = ("sale__invoice_number", "reference")
