from django.shortcuts import render, redirect
from django.contrib.auth import login, logout, authenticate
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.utils.translation import gettext as _

from .forms import RegisterForm
from .models import Profile


def register_view(request):
    if request.method == 'POST':
        form = RegisterForm(request.POST)
        if form.is_valid():
            user = form.save()
            Profile.objects.create(user=user, phone=form.cleaned_data['phone'])
            login(request, user)
            messages.success(request, _('Ro\'yxatdan muvaffaqiyatli o\'tdingiz!'))
            return redirect('menu:home')
    else:
        form = RegisterForm()
    return render(request, 'accounts/register.html', {'form': form})


def login_view(request):
    if request.method == 'POST':
        username = request.POST.get('username')
        password = request.POST.get('password')
        user = authenticate(request, username=username, password=password)
        if user:
            login(request, user)
            return redirect('menu:home')
        messages.error(request, _('Login yoki parol xato'))
    return render(request, 'accounts/login.html')


def logout_view(request):
    logout(request)
    return redirect('menu:home')


@login_required
def profile_view(request):
    profile, _created = Profile.objects.get_or_create(user=request.user)
    if request.method == 'POST':
        profile.phone = request.POST.get('phone', profile.phone)
        profile.default_address = request.POST.get('default_address', profile.default_address)
        profile.save()
        messages.success(request, _('Profil yangilandi'))
    return render(request, 'accounts/profile.html', {'profile': profile})
