"""
Click va Payme uchun to'lov havolalari generatori.
DIQQAT: Bu DEMO/SANDBOX kodi. Haqiqiy productionda ishlashi uchun:
  - Click: real Merchant ID, Service ID va Secret Key kerak (https://docs.click.uz)
  - Payme: real Merchant ID va Secret Key kerak (https://developer.help.paycom.uz)
  - Har ikkalasi uchun ham serverdan-serverga PREPARE/COMPLETE webhook endpointlarini
    to'liq implementatsiya qilish talab etiladi (orders/payment_webhooks.py da namuna berilgan).
"""
import base64
from django.conf import settings
from django.urls import reverse


def build_click_url(order, request):
    """
    Click to'lov havolasini yaratadi.
    Rasmiy format: https://my.click.uz/services/pay?service_id=...&merchant_id=...&amount=...&transaction_param=...
    """
    return_url = request.build_absolute_uri(reverse('orders:payment_success', args=[order.id]))
    params = (
        f"service_id={settings.CLICK_SERVICE_ID}"
        f"&merchant_id={settings.CLICK_MERCHANT_ID}"
        f"&amount={int(order.total)}"
        f"&transaction_param={order.order_number}"
        f"&return_url={return_url}"
    )
    return f"https://my.click.uz/services/pay?{params}"


def build_payme_url(order, request):
    """
    Payme to'lov havolasini yaratadi.
    Payme talabiga ko'ra parametrlar base64 bilan kodlanadi:
    m=merchant_id;ac.order_id=...;a=summa(tiyin) — keyin base64
    """
    amount_tiyin = int(order.total) * 100  # Payme summani tiyinda kutadi
    raw = f"m={settings.PAYME_MERCHANT_ID};ac.order_id={order.order_number};a={amount_tiyin}"
    encoded = base64.b64encode(raw.encode()).decode()
    base_url = "https://test.paycom.uz" if settings.PAYME_TEST_MODE else "https://checkout.paycom.uz"
    return f"{base_url}/{encoded}"


def get_payment_url(order, request):
    if order.payment_method == 'click':
        return build_click_url(order, request)
    elif order.payment_method == 'payme':
        return build_payme_url(order, request)
    return None
