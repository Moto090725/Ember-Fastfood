from django.urls import path
from . import views

app_name = 'orders'

urlpatterns = [
    path('checkout/', views.checkout, name='checkout'),
    path('success/<int:order_id>/', views.order_success, name='order_success'),
    path('tracking/<int:order_id>/', views.order_tracking, name='order_tracking'),
    path('tracking/<int:order_id>/api/', views.order_tracking_status_api, name='order_tracking_api'),
    path('my-orders/', views.my_orders, name='my_orders'),
    path('payment-success/<int:order_id>/', views.payment_success, name='payment_success'),
]
