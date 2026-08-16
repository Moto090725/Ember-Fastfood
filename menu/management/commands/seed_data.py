from django.core.management.base import BaseCommand
from menu.models import Category, Product, SauceOption, DrinkVolume
from orders.models import Courier


class Command(BaseCommand):
    help = 'Namunaviy fastfood ma\'lumotlarini yuklaydi (kategoriya, taom, sous, kuryer)'

    def handle(self, *args, **options):
        self.stdout.write('Ma\'lumotlar yuklanmoqda...')

        categories_data = [
            {'name_uz': 'Hot dog', 'name_ru': 'Хот-дог', 'name_en': 'Hot Dog', 'slug': 'hotdog', 'icon': '🌭', 'order': 1},
            {'name_uz': 'Lavash', 'name_ru': 'Лаваш', 'name_en': 'Lavash', 'slug': 'lavash', 'icon': '🌯', 'order': 2},
            {'name_uz': 'Fri', 'name_ru': 'Картофель фри', 'name_en': 'Fries', 'slug': 'fries', 'icon': '🍟', 'order': 3},
            {'name_uz': 'Burger', 'name_ru': 'Бургер', 'name_en': 'Burger', 'slug': 'burger', 'icon': '🍔', 'order': 4},
            {'name_uz': 'Ichimliklar', 'name_ru': 'Напитки', 'name_en': 'Drinks', 'slug': 'drinks', 'icon': '🥤', 'order': 5},
            {'name_uz': 'Souslar', 'name_ru': 'Соусы', 'name_en': 'Sauces', 'slug': 'sauces', 'icon': '🧂', 'order': 6},
        ]
        cats = {}
        for c in categories_data:
            obj, _ = Category.objects.update_or_create(slug=c['slug'], defaults=c)
            cats[c['slug']] = obj
        self.stdout.write(self.style.SUCCESS(f'{len(cats)} kategoriya yaratildi'))

        sauces_data = [
            {'name_uz': 'Ketchup', 'name_ru': 'Кетчуп', 'name_en': 'Ketchup', 'price': 0, 'is_free': True},
            {'name_uz': 'Mayonez', 'name_ru': 'Майонез', 'name_en': 'Mayo', 'price': 0, 'is_free': True},
            {'name_uz': 'Chili sous', 'name_ru': 'Чили соус', 'name_en': 'Chili Sauce', 'price': 3000, 'is_free': False},
            {'name_uz': 'BBQ sous', 'name_ru': 'Соус BBQ', 'name_en': 'BBQ Sauce', 'price': 3000, 'is_free': False},
            {'name_uz': 'Sarimsoqli sous', 'name_ru': 'Чесночный соус', 'name_en': 'Garlic Sauce', 'price': 3000, 'is_free': False},
            {'name_uz': 'Pishloqli sous', 'name_ru': 'Сырный соус', 'name_en': 'Cheese Sauce', 'price': 4000, 'is_free': False},
        ]
        for s in sauces_data:
            SauceOption.objects.update_or_create(name_uz=s['name_uz'], defaults=s)
        self.stdout.write(self.style.SUCCESS(f'{len(sauces_data)} sous yaratildi'))

        products_data = [
            # Hot dog
            dict(category=cats['hotdog'], name_uz='Klassik hot dog', name_ru='Классический хот-дог', name_en='Classic Hot Dog',
                 description_uz='An\'anaviy sosiska, bulochka va sizning tanlagan souslaringiz bilan.',
                 description_ru='Традиционная сосиска, булочка и соус на выбор.',
                 description_en='Traditional sausage, bun and your choice of sauce.',
                 price=18000, is_popular=True, calories=350, weight_grams=180),
            dict(category=cats['hotdog'], name_uz='Cheesy hot dog', name_ru='Хот-дог с сыром', name_en='Cheesy Hot Dog',
                 description_uz='Eritilgan pishloq va qovurilgan piyoz bilan boyitilgan hot dog.',
                 description_ru='Хот-дог с расплавленным сыром и жареным луком.',
                 description_en='Hot dog loaded with melted cheese and fried onions.',
                 price=24000, is_new=True, calories=420, weight_grams=210),
            dict(category=cats['hotdog'], name_uz='Jalapeno hot dog', name_ru='Хот-дог джалапеньо', name_en='Jalapeno Hot Dog',
                 description_uz='Achchiq jalapeno qalampiri va chili sous bilan.',
                 description_ru='Острый перец халапеньо с соусом чили.',
                 description_en='Spicy jalapeno peppers with chili sauce.',
                 price=22000, is_spicy=True, calories=400, weight_grams=200),

            # Lavash
            dict(category=cats['lavash'], name_uz='Tovuqli lavash', name_ru='Лаваш с курицей', name_en='Chicken Lavash',
                 description_uz='Panjara gril tovuq go\'shti, yangi sabzavotlar va maxsus sous bilan o\'ralgan.',
                 description_ru='Жареная курица гриль, свежие овощи и фирменный соус.',
                 description_en='Grilled chicken, fresh vegetables and signature sauce wrapped in lavash.',
                 price=28000, is_popular=True, calories=520, weight_grams=320),
            dict(category=cats['lavash'], name_uz='Go\'shtli lavash', name_ru='Лаваш с мясом', name_en='Beef Lavash',
                 description_uz='Mol go\'shti, pomidor, salat va sarimsoqli sous.',
                 description_ru='Говядина, помидоры, салат и чесночный соус.',
                 description_en='Beef, tomatoes, lettuce and garlic sauce.',
                 price=32000, calories=580, weight_grams=340),
            dict(category=cats['lavash'], name_uz='Vegetarian lavash', name_ru='Вегетарианский лаваш', name_en='Veggie Lavash',
                 description_uz='Yangi sabzavotlar, pishloq va yashil sous bilan.',
                 description_ru='Свежие овощи, сыр и зелёный соус.',
                 description_en='Fresh vegetables, cheese and green sauce.',
                 price=20000, is_new=True, calories=310, weight_grams=280),

            # Burger
            dict(category=cats['burger'], name_uz='Ember Burger', name_ru='Эмбер Бургер', name_en='Ember Burger',
                 description_uz='Bizning imzoli burgerimiz — mol go\'shti, pishloq, bekon va ember sous.',
                 description_ru='Наш фирменный бургер — говядина, сыр, бекон и эмбер-соус.',
                 description_en='Our signature burger — beef patty, cheese, bacon and ember sauce.',
                 price=35000, is_popular=True, calories=650, weight_grams=350),
            dict(category=cats['burger'], name_uz='Cheeseburger', name_ru='Чизбургер', name_en='Cheeseburger',
                 description_uz='Klassik cheeseburger — mol go\'shti va eritilgan pishloq.',
                 description_ru='Классический чизбургер с говядиной и плавленым сыром.',
                 description_en='Classic cheeseburger with beef patty and melted cheese.',
                 price=26000, calories=480, weight_grams=280),

            # Fri
            dict(category=cats['fries'], name_uz='Klassik fri', name_ru='Картофель фри классический', name_en='Classic Fries',
                 description_uz='Xrustli qovurilgan kartoshka, tuz bilan.',
                 description_ru='Хрустящий жареный картофель с солью.',
                 description_en='Crispy fried potatoes with salt.',
                 price=14000, is_popular=True, calories=280, weight_grams=150),
            dict(category=cats['fries'], name_uz='Pishloqli fri', name_ru='Картофель фри с сыром', name_en='Cheese Fries',
                 description_uz='Eritilgan pishloq sousi bilan qoplangan fri.',
                 description_ru='Картофель фри, покрытый расплавленным сыром.',
                 description_en='Fries covered in melted cheese sauce.',
                 price=19000, is_new=True, calories=380, weight_grams=200),

            # Drinks (razlivnoy — hajm variantlari bilan)
            dict(category=cats['drinks'], name_uz='Cola', name_ru='Кола', name_en='Cola',
                 description_uz='Sovutilgan gazlangan ichimlik.', description_ru='Охлаждённый газированный напиток.',
                 description_en='Chilled carbonated soft drink.', price=8000, calories=140),
            dict(category=cats['drinks'], name_uz='Limonad', name_ru='Лимонад', name_en='Lemonade',
                 description_uz='Yangi limon va yalpiz bilan tabiiy limonad.', description_ru='Натуральный лимонад со свежим лимоном и мятой.',
                 description_en='Fresh natural lemonade with mint.', price=10000, is_new=True, calories=90),
            dict(category=cats['drinks'], name_uz='Milkshake vanil', name_ru='Молочный коктейль ваниль', name_en='Vanilla Milkshake',
                 description_uz='Krem va vanil bilan qalin milkshake.', description_ru='Густой молочный коктейль со сливками и ванилью.',
                 description_en='Thick milkshake with cream and vanilla.', price=16000, is_popular=True, calories=320),
        ]

        created_products = {}
        for p in products_data:
            obj, _ = Product.objects.update_or_create(name_uz=p['name_uz'], defaults=p)
            created_products[p['name_uz']] = obj
        self.stdout.write(self.style.SUCCESS(f'{len(products_data)} mahsulot yaratildi'))

        # Razlivnoy ichimliklar uchun hajm variantlari
        volume_map = {
            'Cola': [(300, 8000), (500, 11000), (1000, 18000)],
            'Limonad': [(300, 10000), (500, 14000), (1000, 22000)],
        }
        for name, volumes in volume_map.items():
            product = created_products.get(name)
            if product:
                for ml, price in volumes:
                    DrinkVolume.objects.update_or_create(product=product, volume_ml=ml, defaults={'price': price})
        self.stdout.write(self.style.SUCCESS('Ichimlik hajmlari yaratildi'))

        couriers_data = [
            {'full_name': 'Aziz Rahimov', 'phone': '+998901234567', 'vehicle': 'moped'},
            {'full_name': 'Bekzod Yusupov', 'phone': '+998907654321', 'vehicle': 'moped'},
            {'full_name': 'Sardor Toshev', 'phone': '+998933456789', 'vehicle': 'bike'},
        ]
        for c in couriers_data:
            Courier.objects.update_or_create(full_name=c['full_name'], defaults=c)
        self.stdout.write(self.style.SUCCESS(f'{len(couriers_data)} kuryer yaratildi'))

        self.stdout.write(self.style.SUCCESS('✅ Barcha namunaviy ma\'lumotlar muvaffaqiyatli yuklandi!'))
