from django.db import models
from django.urls import reverse
from django.utils.translation import get_language


class TranslatableMixin:
    """UZ/RU/EN maydonlari uchun joriy tilga mos qiymatni qaytaruvchi umumiy metod."""

    def _get_translated(self, field_prefix, lang=None):
        lang = lang or get_language() or 'uz'
        if lang not in ('uz', 'ru', 'en'):
            lang = 'uz'
        value = getattr(self, f'{field_prefix}_{lang}', None)
        if not value:
            value = getattr(self, f'{field_prefix}_uz', '')
        return value


class Category(models.Model, TranslatableMixin):
    """Menyu kategoriyasi: Hot dog, Lavash, Fri, Souslar, Ichimliklar ..."""
    name_uz = models.CharField('Nomi (UZ)', max_length=100)
    name_ru = models.CharField('Nomi (RU)', max_length=100)
    name_en = models.CharField('Nomi (EN)', max_length=100)
    slug = models.SlugField(unique=True)
    icon = models.CharField('Icon (emoji yoki class)', max_length=50, blank=True, default='🍔')
    order = models.PositiveIntegerField('Tartib', default=0)
    is_active = models.BooleanField(default=True)

    class Meta:
        verbose_name = 'Kategoriya'
        verbose_name_plural = 'Kategoriyalar'
        ordering = ['order', 'id']

    def __str__(self):
        return self.name_uz

    def get_name(self, lang=None):
        return self._get_translated('name', lang)


class Product(models.Model, TranslatableMixin):
    """Taom / mahsulot: hot dog, lavash, fri, ichimlik va h.k."""
    category = models.ForeignKey(Category, on_delete=models.CASCADE, related_name='products')

    name_uz = models.CharField('Nomi (UZ)', max_length=150)
    name_ru = models.CharField('Nomi (RU)', max_length=150)
    name_en = models.CharField('Nomi (EN)', max_length=150)

    description_uz = models.TextField('Tavsif (UZ)', blank=True)
    description_ru = models.TextField('Tavsif (RU)', blank=True)
    description_en = models.TextField('Tavsif (EN)', blank=True)

    price = models.DecimalField('Narxi (so\'m)', max_digits=10, decimal_places=0)
    old_price = models.DecimalField('Eski narx (chegirma uchun)', max_digits=10, decimal_places=0,
                                     null=True, blank=True)

    image = models.ImageField('Rasm', upload_to='products/', blank=True, null=True)

    is_spicy = models.BooleanField('Achchiq', default=False)
    is_new = models.BooleanField('Yangi', default=False)
    is_popular = models.BooleanField('Ommabop', default=False)
    is_available = models.BooleanField('Mavjud', default=True)

    calories = models.PositiveIntegerField('Kaloriya', null=True, blank=True)
    weight_grams = models.PositiveIntegerField('Og\'irligi (gr)', null=True, blank=True)

    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name = 'Mahsulot'
        verbose_name_plural = 'Mahsulotlar'
        ordering = ['-is_popular', 'name_uz']

    def __str__(self):
        return self.name_uz

    def get_name(self, lang=None):
        return self._get_translated('name', lang)

    def get_description(self, lang=None):
        return self._get_translated('description', lang)

    def get_absolute_url(self):
        return reverse('menu:product_detail', args=[self.id])

    @property
    def discount_percent(self):
        if self.old_price and self.old_price > self.price:
            return int(100 - (self.price * 100 / self.old_price))
        return 0


class SauceOption(models.Model, TranslatableMixin):
    """Souslar: ketchup, mayonez, chili, BBQ va h.k. — mahsulotga qo'shimcha sifatida tanlanadi"""
    name_uz = models.CharField('Nomi (UZ)', max_length=100)
    name_ru = models.CharField('Nomi (RU)', max_length=100)
    name_en = models.CharField('Nomi (EN)', max_length=100)
    price = models.DecimalField('Narxi (so\'m)', max_digits=10, decimal_places=0, default=0)
    is_free = models.BooleanField('Bepul', default=False)

    class Meta:
        verbose_name = 'Sous'
        verbose_name_plural = 'Souslar'

    def __str__(self):
        return self.name_uz

    def get_name(self, lang=None):
        return self._get_translated('name', lang)


class DrinkVolume(models.Model):
    """Razlivnoy ichimliklar uchun hajm variantlari: 0.3L, 0.5L, 1L"""
    product = models.ForeignKey(Product, on_delete=models.CASCADE, related_name='volumes')
    volume_ml = models.PositiveIntegerField('Hajmi (ml)')
    price = models.DecimalField('Narxi (so\'m)', max_digits=10, decimal_places=0)

    class Meta:
        verbose_name = 'Ichimlik hajmi'
        verbose_name_plural = 'Ichimlik hajmlari'
        ordering = ['volume_ml']

    def __str__(self):
        return f'{self.product.name_uz} - {self.volume_ml}ml'
