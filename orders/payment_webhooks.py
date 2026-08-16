"""
Click va Payme'ning server-to-server webhooklari uchun NAMUNA.
Bular hozircha urls.py'ga ulanmagan — chunki ular ishlashi uchun
HAQIQIY merchant kalitlari va Click/Payme'da ro'yxatdan o'tgan
qaytish (callback) manzili kerak bo'ladi.

Productionga chiqarishda quyidagilarni bajarish kerak:
1. https://docs.click.uz va https://developer.help.paycom.uz saytlaridan
   rasmiy hujjatlarni o'qib chiqish
2. settings.py dagi CLICK_* va PAYME_* qiymatlarini haqiqiylariga almashtirish
3. Quyidagi view'larni orders/urls.py ga ulash:
     path('payment/click/webhook/', click_webhook, name='click_webhook'),
     path('payment/payme/webhook/', payme_webhook, name='payme_webhook'),
4. CSRF exempt qilish (tashqi tizimlardan POST keladi)
"""
import json
import hashlib
from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt
from django.conf import settings
from .models import Order


@csrf_exempt
def click_webhook(request):
    """
    Click PREPARE va COMPLETE so'rovlarini qabul qiladi.
    Click POST orqali quyidagi fieldlarni yuboradi:
    click_trans_id, service_id, merchant_trans_id, amount, action, sign_string, sign_time ...
    """
    data = request.POST
    action = data.get('action')  # '0' = Prepare, '1' = Complete
    merchant_trans_id = data.get('merchant_trans_id')  # bizning order_number

    try:
        order = Order.objects.get(order_number=merchant_trans_id)
    except Order.DoesNotExist:
        return JsonResponse({'error': -5, 'error_note': 'Order not found'})

    # Imzoni tekshirish (sign_string) — real integratsiyada MAJBURIY
    # sign_string = md5(click_trans_id + service_id + SECRET_KEY + merchant_trans_id + amount + action + sign_time)
    # Bu yerda soddalashtirilgan, productionda to'liq tekshiruv yozilishi shart.

    if action == '0':  # Prepare
        return JsonResponse({
            'click_trans_id': data.get('click_trans_id'),
            'merchant_trans_id': merchant_trans_id,
            'merchant_prepare_id': order.id,
            'error': 0,
            'error_note': 'Success',
        })
    elif action == '1':  # Complete
        order.is_paid = True
        order.payment_transaction_id = data.get('click_trans_id', '')
        order.save()
        return JsonResponse({
            'click_trans_id': data.get('click_trans_id'),
            'merchant_trans_id': merchant_trans_id,
            'merchant_confirm_id': order.id,
            'error': 0,
            'error_note': 'Success',
        })

    return JsonResponse({'error': -3, 'error_note': 'Unknown action'})


@csrf_exempt
def payme_webhook(request):
    """
    Payme JSON-RPC formatida so'rov yuboradi: CheckPerformTransaction,
    CreateTransaction, PerformTransaction, CancelTransaction, CheckTransaction.
    Bu yerda faqat skelet ko'rsatilgan.
    """
    try:
        payload = json.loads(request.body)
    except json.JSONDecodeError:
        return JsonResponse({'error': {'code': -32700, 'message': 'Parse error'}})

    method = payload.get('method')
    params = payload.get('params', {})

    if method == 'CheckPerformTransaction':
        account = params.get('account', {})
        order_id = account.get('order_id')
        try:
            Order.objects.get(order_number=order_id)
            return JsonResponse({'result': {'allow': True}})
        except Order.DoesNotExist:
            return JsonResponse({'error': {'code': -31050, 'message': 'Order not found'}})

    # CreateTransaction, PerformTransaction, CancelTransaction, CheckTransaction
    # uchun to'liq implementatsiya rasmiy Payme hujjatlariga asosan yoziladi.
    return JsonResponse({'error': {'code': -32601, 'message': 'Method not implemented in demo'}})
