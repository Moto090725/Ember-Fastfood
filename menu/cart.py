"""
Session-based savat (cart) logikasi.
Savat sessiyada JSON ko'rinishida saqlanadi — DB'ga yozilmaydi buyurtma tasdiqlanmaguncha.
"""
from decimal import Decimal
from menu.models import Product, SauceOption, DrinkVolume

CART_SESSION_KEY = 'cart'


class Cart:
    def __init__(self, request):
        self.session = request.session
        cart = self.session.get(CART_SESSION_KEY)
        if cart is None:
            cart = {}
            self.session[CART_SESSION_KEY] = cart
        self.cart = cart

    def _make_key(self, product_id, sauce_ids, volume_id):
        sauce_part = '-'.join(str(s) for s in sorted(sauce_ids)) if sauce_ids else 'none'
        vol_part = str(volume_id) if volume_id else 'none'
        return f'{product_id}_{vol_part}_{sauce_part}'

    def add(self, product, quantity=1, sauce_ids=None, volume_id=None):
        sauce_ids = sauce_ids or []
        key = self._make_key(product.id, sauce_ids, volume_id)

        unit_price = product.price
        if volume_id:
            try:
                vol = DrinkVolume.objects.get(id=volume_id, product=product)
                unit_price = vol.price
            except DrinkVolume.DoesNotExist:
                pass

        sauces_price = Decimal(0)
        if sauce_ids:
            sauces = SauceOption.objects.filter(id__in=sauce_ids)
            sauces_price = sum((s.price for s in sauces), Decimal(0))

        line_unit_price = unit_price + sauces_price

        if key in self.cart:
            self.cart[key]['quantity'] += quantity
        else:
            self.cart[key] = {
                'product_id': product.id,
                'quantity': quantity,
                'unit_price': str(line_unit_price),
                'sauce_ids': sauce_ids,
                'volume_id': volume_id,
            }
        self.save()

    def update_quantity(self, key, quantity):
        if key in self.cart:
            if quantity <= 0:
                del self.cart[key]
            else:
                self.cart[key]['quantity'] = quantity
            self.save()

    def remove(self, key):
        if key in self.cart:
            del self.cart[key]
            self.save()

    def clear(self):
        self.session[CART_SESSION_KEY] = {}
        self.save()

    def save(self):
        self.session[CART_SESSION_KEY] = self.cart
        self.session.modified = True

    def __iter__(self):
        product_ids = [item['product_id'] for item in self.cart.values()]
        products = Product.objects.filter(id__in=product_ids).select_related('category')
        products_map = {p.id: p for p in products}

        for key, item in self.cart.items():
            product = products_map.get(item['product_id'])
            if not product:
                continue
            sauces = SauceOption.objects.filter(id__in=item.get('sauce_ids', []))
            volume = None
            if item.get('volume_id'):
                volume = DrinkVolume.objects.filter(id=item['volume_id']).first()

            unit_price = Decimal(item['unit_price'])
            yield {
                'key': key,
                'product': product,
                'quantity': item['quantity'],
                'unit_price': unit_price,
                'line_total': unit_price * item['quantity'],
                'sauces': sauces,
                'volume': volume,
            }

    def __len__(self):
        return sum(item['quantity'] for item in self.cart.values())

    def get_total(self):
        total = Decimal(0)
        for item in self:
            total += item['line_total']
        return total
