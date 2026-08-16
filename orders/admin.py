from django.contrib import admin
from .models import Order, OrderItem, OrderStatusHistory, Courier


class OrderItemInline(admin.TabularInline):
    model = OrderItem
    extra = 0
    readonly_fields = ['product_name', 'quantity', 'unit_price']


class OrderStatusHistoryInline(admin.TabularInline):
    model = OrderStatusHistory
    extra = 0
    readonly_fields = ['status', 'timestamp', 'note']


@admin.register(Order)
class OrderAdmin(admin.ModelAdmin):
    list_display = ['order_number', 'customer_name', 'customer_phone', 'status', 'total',
                     'payment_method', 'is_paid', 'courier', 'created_at']
    list_filter = ['status', 'payment_method', 'is_paid']
    list_editable = ['status']
    search_fields = ['order_number', 'customer_name', 'customer_phone']
    inlines = [OrderItemInline, OrderStatusHistoryInline]
    readonly_fields = ['order_number', 'created_at', 'updated_at']


@admin.register(Courier)
class CourierAdmin(admin.ModelAdmin):
    list_display = ['full_name', 'phone', 'vehicle', 'is_active']
    list_editable = ['is_active']
