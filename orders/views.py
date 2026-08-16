import random
from decimal import Decimal

from django.shortcuts import render, redirect, get_object_or_404
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.http import JsonResponse
from django.utils import timezone
from django.utils.translation import gettext as _
from django.urls import reverse

from menu.cart import Cart
from .models import Order, OrderItem, OrderStatusHistory, Courier
from .forms import CheckoutForm
from .payments import get_payment_url

DELIVERY_FEE = Decimal(15000)


def checkout(request):
    cart = Cart(request)
    if len(cart) == 0:
        messages.warning(request, _('Savatingiz bo\'sh'))
        return redirect('menu:menu_list')

    if request.method == 'POST':
        form = CheckoutForm(request.POST)
        if form.is_valid():
            order = form.save(commit=False)
            if request.user.is_authenticated:
                order.user = request.user

            subtotal = cart.get_total()
            order.subtotal = subtotal
            order.delivery_fee = DELIVERY_FEE
            order.total = subtotal + DELIVERY_FEE
            order.status = 'pending'
            order.save()

            for item in cart:
                order_item = OrderItem.objects.create(
                    order=order,
                    product=item['product'],
                    product_name=item['product'].name_uz,
                    quantity=item['quantity'],
                    unit_price=item['unit_price'],
                    volume=item['volume'],
                )
                if item['sauces']:
                    order_item.sauces.set(item['sauces'])

            OrderStatusHistory.objects.create(order=order, status='pending', note='Buyurtma yaratildi')

            cart.clear()

            if order.payment_method in ('click', 'payme'):
                payment_url = get_payment_url(order, request)
                return redirect(payment_url)

            # Naqd yoki karta bo'lsa — to'g'ridan-to'g'ri qabul qilinadi
            _simulate_order_progression_start(order)
            return redirect('orders:order_success', order_id=order.id)
    else:
        initial = {}
        if request.user.is_authenticated:
            initial['customer_name'] = request.user.get_full_name() or request.user.username
            if hasattr(request.user, 'profile'):
                initial['customer_phone'] = request.user.profile.phone
                initial['address_text'] = request.user.profile.default_address
        form = CheckoutForm(initial=initial)

    context = {
        'form': form,
        'cart': cart,
        'delivery_fee': DELIVERY_FEE,
        'grand_total': cart.get_total() + DELIVERY_FEE,
    }
    return render(request, 'orders/checkout.html', context)


def _simulate_order_progression_start(order):
    """Buyurtmaga tasodifiy dastavchik biriktiradi va boshlang'ich holatga o'tkazadi."""
    courier = Courier.objects.filter(is_active=True).order_by('?').first()
    if courier:
        order.courier = courier
    order.status = 'confirmed'
    order.confirmed_at = timezone.now()
    order.estimated_minutes = random.randint(25, 45)
    order.save()
    OrderStatusHistory.objects.create(order=order, status='confirmed', note='Restoran buyurtmani qabul qildi')


def order_success(request, order_id):
    order = get_object_or_404(Order, id=order_id)
    return render(request, 'orders/order_success.html', {'order': order})


def order_tracking(request, order_id):
    order = get_object_or_404(Order, id=order_id)
    context = {'order': order}
    return render(request, 'orders/tracking.html', context)


def order_tracking_status_api(request, order_id):
    """
    Frontendning setInterval so'roviga javob beruvchi API.
    Real vaqt simulyatsiyasi: order.created_at dan o'tgan vaqtga qarab
    statusni avtomatik bosqichma-bosqich o'zgartiradi va kuryer koordinatalarini yangilaydi.
    """
    order = get_object_or_404(Order, id=order_id)
    _auto_progress_order(order)

    courier_data = None
    if order.courier:
        courier_data = {
            'name': order.courier.full_name,
            'phone': order.courier.phone,
            'lat': order.courier.current_lat,
            'lng': order.courier.current_lng,
            'vehicle': order.courier.get_vehicle_display(),
        }

    return JsonResponse({
        'status': order.status,
        'status_display': order.get_status_display(),
        'progress_percent': order.progress_percent,
        'eta_minutes_left': order.eta_minutes_left,
        'courier': courier_data,
        'destination': {'lat': order.address_lat, 'lng': order.address_lng},
    })


def _auto_progress_order(order):
    """
    Demo maqsadida: buyurtma yaratilganidan beri o'tgan vaqtga qarab
    statusni avtomatik oshirib boradi va kuryerni manzil tomon "yuradi".
    """
    if order.status in ('delivered', 'cancelled'):
        return

    elapsed_min = (timezone.now() - order.created_at).total_seconds() / 60
    total = order.estimated_minutes or 35

    old_status = order.status
    if elapsed_min < total * 0.15:
        new_status = 'confirmed'
    elif elapsed_min < total * 0.45:
        new_status = 'cooking'
    elif elapsed_min < total:
        new_status = 'on_the_way'
    else:
        new_status = 'delivered'

    if new_status != old_status:
        order.status = new_status
        if new_status == 'delivered':
            order.delivered_at = timezone.now()
        order.save()
        OrderStatusHistory.objects.create(order=order, status=new_status)

    # Kuryer koordinatasini restorandan mijozga tomon interpolyatsiya qilish
    if order.status == 'on_the_way' and order.courier and order.address_lat and order.address_lng:
        progress_ratio = min(1.0, max(0.0, (elapsed_min - total * 0.45) / (total * 0.55)))
        restaurant_lat, restaurant_lng = 41.311081, 69.240562  # Toshkent markazi (demo)
        order.courier.current_lat = restaurant_lat + (order.address_lat - restaurant_lat) * progress_ratio
        order.courier.current_lng = restaurant_lng + (order.address_lng - restaurant_lng) * progress_ratio
        order.courier.save()


@login_required
def my_orders(request):
    orders = Order.objects.filter(user=request.user)
    return render(request, 'orders/my_orders.html', {'orders': orders})


def payment_success(request, order_id):
    """Click/Payme dan qaytgandan keyingi return_url"""
    order = get_object_or_404(Order, id=order_id)
    order.is_paid = True
    order.save()
    _simulate_order_progression_start(order)
    messages.success(request, _('To\'lov muvaffaqiyatli amalga oshirildi'))
    return redirect('orders:order_tracking', order_id=order.id)
