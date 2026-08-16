from django.db import models
from django.contrib.auth.models import User
from django.utils import timezone
import random
import string


def generate_order_number():
    return ''.join(random.choices(string.digits, k=6))


class Courier(models.Model):
    """Dastavchik"""
    full_name = models.CharField('F.I.O', max_length=150)
    phone = models.CharField('Telefon', max_length=20)
    photo = models.ImageField('Rasm', upload_to='couriers/', blank=True, null=True)
    vehicle = models.CharField('Transport', max_length=100, default='Moped',
                                choices=[('moped', 'Moped'), ('car', 'Avtomobil'), ('bike', 'Velosiped')])
    is_active = models.BooleanField('Faol', default=True)
    current_lat = models.FloatField('Joriy kenglik', default=41.311081)
    current_lng = models.FloatField('Joriy uzunlik', default=69.240562)

    class Meta:
        verbose_name = 'Dastavchik'
        verbose_name_plural = 'Dastavchiklar'

    def __str__(self):
        return self.full_name


class Order(models.Model):
    STATUS_CHOICES = [
        ('pending', 'Kutilmoqda'),
        ('confirmed', 'Qabul qilindi'),
        ('cooking', 'Tayyorlanmoqda'),
        ('on_the_way', 'Yo\'lda'),
        ('delivered', 'Yetkazildi'),
        ('cancelled', 'Bekor qilindi'),
    ]

    PAYMENT_CHOICES = [
        ('cash', 'Naqd pul'),
        ('click', 'Click'),
        ('payme', 'Payme'),
        ('card', 'Karta orqali'),
    ]

    order_number = models.CharField('Buyurtma raqami', max_length=10, unique=True,
                                     default=generate_order_number)
    user = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True, related_name='orders')

    # Mijoz ma'lumotlari (auth bo'lmasa ham buyurtma qilish mumkin)
    customer_name = models.CharField('Mijoz ismi', max_length=150)
    customer_phone = models.CharField('Telefon', max_length=20)

    # Yetkazib berish manzili
    address_text = models.CharField('Manzil', max_length=255)
    address_lat = models.FloatField('Kenglik', null=True, blank=True)
    address_lng = models.FloatField('Uzunlik', null=True, blank=True)
    comment = models.TextField('Izoh', blank=True)

    status = models.CharField('Holati', max_length=20, choices=STATUS_CHOICES, default='pending')
    payment_method = models.CharField('To\'lov usuli', max_length=20, choices=PAYMENT_CHOICES, default='cash')
    is_paid = models.BooleanField('To\'landi', default=False)
    payment_transaction_id = models.CharField('Tranzaksiya ID', max_length=100, blank=True)

    subtotal = models.DecimalField('Mahsulotlar summasi', max_digits=12, decimal_places=0, default=0)
    delivery_fee = models.DecimalField('Yetkazib berish narxi', max_digits=10, decimal_places=0, default=15000)
    total = models.DecimalField('Umumiy summa', max_digits=12, decimal_places=0, default=0)

    courier = models.ForeignKey(Courier, on_delete=models.SET_NULL, null=True, blank=True, related_name='orders')
    estimated_minutes = models.PositiveIntegerField('Taxminiy vaqt (daqiqa)', default=35)

    created_at = models.DateTimeField('Yaratilgan vaqt', auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    confirmed_at = models.DateTimeField(null=True, blank=True)
    delivered_at = models.DateTimeField(null=True, blank=True)

    class Meta:
        verbose_name = 'Buyurtma'
        verbose_name_plural = 'Buyurtmalar'
        ordering = ['-created_at']

    def __str__(self):
        return f'#{self.order_number} - {self.customer_name}'

    @property
    def eta_minutes_left(self):
        """Hozirgi vaqtga nisbatan qolgan daqiqalarni hisoblash"""
        if self.status in ('delivered', 'cancelled'):
            return 0
        elapsed = (timezone.now() - self.created_at).total_seconds() / 60
        left = max(0, self.estimated_minutes - int(elapsed))
        return left

    @property
    def progress_percent(self):
        """Status bosqichiga qarab progress-bar foizi"""
        mapping = {
            'pending': 5,
            'confirmed': 25,
            'cooking': 50,
            'on_the_way': 80,
            'delivered': 100,
            'cancelled': 0,
        }
        return mapping.get(self.status, 0)


class OrderItem(models.Model):
    order = models.ForeignKey(Order, on_delete=models.CASCADE, related_name='items')
    product = models.ForeignKey('menu.Product', on_delete=models.SET_NULL, null=True, related_name='+')
    product_name = models.CharField('Mahsulot nomi', max_length=150)  # snapshot
    quantity = models.PositiveIntegerField('Miqdori', default=1)
    unit_price = models.DecimalField('Birlik narxi', max_digits=10, decimal_places=0)

    sauces = models.ManyToManyField('menu.SauceOption', blank=True, related_name='order_items')
    volume = models.ForeignKey('menu.DrinkVolume', on_delete=models.SET_NULL, null=True, blank=True, related_name='+')

    class Meta:
        verbose_name = 'Buyurtma mahsuloti'
        verbose_name_plural = 'Buyurtma mahsulotlari'

    def __str__(self):
        return f'{self.product_name} x{self.quantity}'

    @property
    def line_total(self):
        return self.unit_price * self.quantity


class OrderStatusHistory(models.Model):
    """Har bir status o'zgarishini tarixga yozib borish (tracking uchun)"""
    order = models.ForeignKey(Order, on_delete=models.CASCADE, related_name='status_history')
    status = models.CharField(max_length=20, choices=Order.STATUS_CHOICES)
    timestamp = models.DateTimeField(auto_now_add=True)
    note = models.CharField(max_length=255, blank=True)

    class Meta:
        ordering = ['timestamp']
        verbose_name = 'Status tarixi'
        verbose_name_plural = 'Status tarixlari'
