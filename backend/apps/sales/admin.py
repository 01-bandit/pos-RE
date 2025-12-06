from django.contrib import admin

from .models import Coupon, Sale, SaleLine


class SaleLineInline(admin.TabularInline):
    model = SaleLine
    extra = 0
    readonly_fields = ("line_total",)


@admin.register(Sale)
class SaleAdmin(admin.ModelAdmin):
    list_display = (
        "invoice_number",
        "cashier",
        "status",
        "total_amount",
        "paid_at",
        "created_at",
    )
    search_fields = ("invoice_number",)
    list_filter = ("status", "paid_at")
    inlines = [SaleLineInline]


@admin.register(Coupon)
class CouponAdmin(admin.ModelAdmin):
    list_display = (
        "code",
        "discount_type",
        "value",
        "is_active",
        "starts_at",
        "ends_at",
        "uses",
        "max_uses",
    )
    search_fields = ("code",)
    list_filter = ("discount_type", "is_active")
