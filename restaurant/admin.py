from django.contrib import admin

from .models import Category, MenuItem, Order, OrderItem


@admin.register(Category)
class CategoryAdmin(admin.ModelAdmin):
    list_display = ["name", "icon", "sort_order"]
    prepopulated_fields = {"slug": ["name"]}


@admin.register(MenuItem)
class MenuItemAdmin(admin.ModelAdmin):
    list_display = ["name", "category", "price", "is_vegetarian", "is_available", "is_featured"]
    list_editable = ["price", "is_available", "is_featured"]
    list_filter = ["category", "is_vegetarian", "is_alcoholic", "is_available"]
    search_fields = ["name"]


class OrderItemInline(admin.TabularInline):
    model = OrderItem
    extra = 0


@admin.register(Order)
class OrderAdmin(admin.ModelAdmin):
    list_display = ["id", "customer_name", "order_type", "status", "total", "created_at"]
    list_filter = ["status", "order_type", "created_at"]
    search_fields = ["customer_name", "phone"]
    inlines = [OrderItemInline]
