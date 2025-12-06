from django.contrib import admin

from .models import Rental, RentalItem, ReturnEvent


class RentalItemInline(admin.TabularInline):
    model = RentalItem
    extra = 0
    readonly_fields = ("returned_flag", "returned_at")


@admin.register(Rental)
class RentalAdmin(admin.ModelAdmin):
    list_display = (
        "id",
        "customer_phone",
        "status",
        "opened_at",
        "closed_at",
        "created_by",
        "created_at",
    )
    search_fields = ("customer_phone",)
    list_filter = ("status",)
    inlines = [RentalItemInline]


@admin.register(RentalItem)
class RentalItemAdmin(admin.ModelAdmin):
    list_display = (
        "rental",
        "item",
        "rented_at",
        "due_at",
        "returned_flag",
        "returned_at",
    )
    list_filter = ("returned_flag",)
    search_fields = ("rental__customer_phone", "item__sku")


@admin.register(ReturnEvent)
class ReturnEventAdmin(admin.ModelAdmin):
    list_display = ("rental_item", "processed_by", "processed_at")
    list_filter = ("processed_at",)
