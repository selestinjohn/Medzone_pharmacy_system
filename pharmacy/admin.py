from django.contrib import admin
from .models import MedicineName, Sale, StockAdjustment, AuditLog


@admin.register(MedicineName)
class MedicineNameAdmin(admin.ModelAdmin):
    list_display = ("name",)
    search_fields = ("name",)


@admin.register(Sale)
class SaleAdmin(admin.ModelAdmin):
    list_display = ("medicine_name", "quantity", "buying_price", "selling_price", "total", "profit", "cashier", "created_at")
    list_filter = ("created_at", "cashier")
    search_fields = ("medicine_name__name",)
    readonly_fields = ("total", "profit")


@admin.register(StockAdjustment)
class StockAdjustmentAdmin(admin.ModelAdmin):
    list_display = ("medicine_name", "change", "reason", "admin", "created_at")
    list_filter = ("reason", "admin", "created_at")
    search_fields = ("medicine_name__name",)


@admin.register(AuditLog)
class AuditLogAdmin(admin.ModelAdmin):
    list_display = ("user", "action", "created_at")
    list_filter = ("created_at", "user")
    search_fields = ("action",)
    readonly_fields = ("created_at",)
