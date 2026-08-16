from django.contrib import admin
from .models import Category, Product, SauceOption, DrinkVolume


class DrinkVolumeInline(admin.TabularInline):
    model = DrinkVolume
    extra = 1


@admin.register(Category)
class CategoryAdmin(admin.ModelAdmin):
    list_display = ['name_uz', 'name_ru', 'name_en', 'slug', 'icon', 'order', 'is_active']
    prepopulated_fields = {'slug': ('name_uz',)}
    list_editable = ['order', 'is_active']


@admin.register(Product)
class ProductAdmin(admin.ModelAdmin):
    list_display = ['name_uz', 'category', 'price', 'is_available', 'is_popular', 'is_new', 'is_spicy']
    list_filter = ['category', 'is_available', 'is_popular', 'is_new', 'is_spicy']
    list_editable = ['is_available', 'is_popular', 'is_new']
    search_fields = ['name_uz', 'name_ru', 'name_en']
    inlines = [DrinkVolumeInline]
    fieldsets = (
        ('Asosiy', {'fields': ('category', 'image', 'price', 'old_price')}),
        ('Nomlar', {'fields': ('name_uz', 'name_ru', 'name_en')}),
        ('Tavsiflar', {'fields': ('description_uz', 'description_ru', 'description_en')}),
        ('Xususiyatlar', {'fields': ('is_spicy', 'is_new', 'is_popular', 'is_available', 'calories', 'weight_grams')}),
    )


@admin.register(SauceOption)
class SauceOptionAdmin(admin.ModelAdmin):
    list_display = ['name_uz', 'name_ru', 'name_en', 'price', 'is_free']
    list_editable = ['price', 'is_free']
