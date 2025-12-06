from django.contrib import admin
from django.urls import path, include
from django.http import HttpResponse


def healthcheck(_request):
    return HttpResponse("ok")


urlpatterns = [
    path("admin/", admin.site.urls),
    path("health/", healthcheck),
    path("accounts/", include("apps.accounts.urls")),
    path("inventory/", include("apps.inventory.urls")),
    path("sales/", include("apps.sales.urls")),
    path("rentals/", include("apps.rentals.urls")),
    path("payments/", include("apps.payments.urls")),
]
