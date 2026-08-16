from django.shortcuts import render, redirect, get_object_or_404
from django.contrib import messages
from django.views.decorators.http import require_POST
from django.utils.translation import gettext as _
from django.http import JsonResponse

from .models import Category, Product, SauceOption
from .cart import Cart


def home(request):
    categories = Category.objects.filter(is_active=True).prefetch_related('products')
    popular = Product.objects.filter(is_popular=True, is_available=True)[:6]
    new_items = Product.objects.filter(is_new=True, is_available=True)[:6]
    context = {
        'categories': categories,
        'popular': popular,
        'new_items': new_items,
    }
    return render(request, 'menu/home.html', context)


def menu_list(request):
    categories = Category.objects.filter(is_active=True)
    category_slug = request.GET.get('category')
    products = Product.objects.filter(is_available=True).select_related('category')
    if category_slug:
        products = products.filter(category__slug=category_slug)
    context = {
        'categories': categories,
        'products': products,
        'active_category': category_slug,
    }
    return render(request, 'menu/menu_list.html', context)


def product_detail(request, pk):
    product = get_object_or_404(Product, pk=pk, is_available=True)
    sauces = SauceOption.objects.all()
    volumes = product.volumes.all()
    context = {
        'product': product,
        'sauces': sauces,
        'volumes': volumes,
    }
    return render(request, 'menu/product_detail.html', context)


def about(request):
    return render(request, 'menu/about.html')


# ---------------- CART VIEWS ----------------

def cart_detail(request):
    cart = Cart(request)
    context = {'cart': cart}
    return render(request, 'menu/cart.html', context)


@require_POST
def cart_add(request, product_id):
    product = get_object_or_404(Product, id=product_id)
    cart = Cart(request)
    quantity = int(request.POST.get('quantity', 1))
    sauce_ids = request.POST.getlist('sauces')
    volume_id = request.POST.get('volume') or None
    cart.add(product, quantity=quantity, sauce_ids=sauce_ids, volume_id=volume_id)
    messages.success(request, _('Mahsulot savatga qo\'shildi'))

    if request.headers.get('x-requested-with') == 'XMLHttpRequest':
        return JsonResponse({'success': True, 'cart_count': len(cart)})
    return redirect(request.META.get('HTTP_REFERER', 'menu:home'))


@require_POST
def cart_update(request, key):
    cart = Cart(request)
    quantity = int(request.POST.get('quantity', 1))
    cart.update_quantity(key, quantity)
    if request.headers.get('x-requested-with') == 'XMLHttpRequest':
        return JsonResponse({'success': True, 'cart_count': len(cart), 'cart_total': str(cart.get_total())})
    return redirect('menu:cart_detail')


@require_POST
def cart_remove(request, key):
    cart = Cart(request)
    cart.remove(key)
    messages.info(request, _('Mahsulot savatdan olib tashlandi'))
    return redirect('menu:cart_detail')


def set_language_preference(request):
    """Foydalanuvchi tanlagan tilni saqlash (profil bo'lsa)"""
    lang = request.GET.get('lang', 'uz')
    if request.user.is_authenticated and hasattr(request.user, 'profile'):
        request.user.profile.preferred_language = lang
        request.user.profile.save()
    return redirect(request.META.get('HTTP_REFERER', '/'))
