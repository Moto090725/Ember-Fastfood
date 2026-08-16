from django.db import models
from django.contrib.auth.models import User


class Profile(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name='profile')
    phone = models.CharField('Telefon', max_length=20, blank=True)
    default_address = models.CharField('Doimiy manzil', max_length=255, blank=True)
    default_lat = models.FloatField(null=True, blank=True)
    default_lng = models.FloatField(null=True, blank=True)
    preferred_language = models.CharField(
        'Tanlagan til', max_length=5,
        choices=[('uz', "O'zbekcha"), ('ru', 'Русский'), ('en', 'English')],
        default='uz'
    )

    class Meta:
        verbose_name = 'Profil'
        verbose_name_plural = 'Profillar'

    def __str__(self):
        return self.user.username
