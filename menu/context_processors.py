from menu.cart import Cart


def cart_info(request):
    cart = Cart(request)
    return {
        'cart_count': len(cart),
        'cart_total': cart.get_total(),
    }
