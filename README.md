# 🔥 EMBER FAST — Fastfood yetkazib berish platformasi

Django asosida qurilgan, 3 tilli (O'zbekcha / Русский / English) to'liq fastfood
buyurtma va yetkazib berish platformasi. Hot dog, lavash, burger, fri, souslar
va razlivnoy ichimliklar menyusi, savat, checkout, Click/Payme to'lov integratsiyasi
va xaritada jonli kuryer tracking bilan.

## Xususiyatlar

- **3 tilli interfeys (UZ/RU/EN)** — navbar'dagi til tugmasi orqali istalgan vaqt
  almashtirish mumkin, barcha matnlar (interfeys + mahsulot nomlari/tavsiflari)
  tanlangan tilga avtomatik o'giriladi
- **To'liq menyu tizimi** — kategoriyalar, souslar (bepul/pullik), razlivnoy
  ichimliklar uchun hajm variantlari (0.3L / 0.5L / 1L)
- **Session-based savat** — ro'yxatdan o'tmasdan ham foydalanish mumkin
- **Checkout** — Leaflet.js interaktiv xaritasi orqali aniq manzil tanlash
- **To'lov usullari** — Naqd pul, Karta, Click, Payme (Click/Payme demo/sandbox
  rejimida — productionga chiqarish uchun pastdagi bo'limga qarang)
- **Jonli buyurtma tracking** — status progress-bar (Qabul qilindi → Tayyorlanmoqda
  → Yo'lda → Yetkazildi), xaritada kuryer harakati simulyatsiyasi, ETA hisoblagich,
  4 soniyada yangilanuvchi real-time API
- **Foydalanuvchi tizimi** — ro'yxatdan o'tish, kirish, profil, buyurtmalar tarixi
- **Admin panel** — barcha mahsulot, buyurtma, kuryerlarni boshqarish

## O'rnatish

```bash
# 1. Repository'ni oching / arxivdan chiqaring
cd fastfood

# 2. Virtual environment yarating (tavsiya etiladi)
python3 -m venv venv
source venv/bin/activate      # Windows: venv\Scripts\activate

# 3. Kutubxonalarni o'rnating
pip install -r requirements.txt

# 4. Ma'lumotlar bazasini tayyorlang
python manage.py migrate

# 5. Tarjimalarni kompilyatsiya qiling (agar gettext o'rnatilgan bo'lsa)
python manage.py compilemessages

# 6. Namunaviy ma'lumotlarni yuklang (kategoriya, taom, sous, kuryer)
python manage.py seed_data

# 7. Admin foydalanuvchi yarating
python manage.py createsuperuser

# 8. Serverni ishga tushiring
python manage.py runserver
```

Brauzerda oching: **http://127.0.0.1:8000/uz/** (yoki `/ru/`, `/en/`)

Admin panel: **http://127.0.0.1:8000/uz/admin/**

## Loyiha strukturasi

```
fastfood/
├── fastfood_project/      # Asosiy sozlamalar (settings, urls)
├── menu/                  # Kategoriya, mahsulot, sous, savat logikasi
├── orders/                # Buyurtma, checkout, tracking, to'lov
├── accounts/               # Ro'yxatdan o'tish, login, profil
├── templates/              # Barcha HTML shablonlar
├── static/css/main.css     # Premium qora-olov dizayn tizimi
├── static/js/main.js       # Savat AJAX, til dropdown
├── locale/{ru,en}/         # Tarjima fayllari (.po/.mo)
└── media/products/         # Yuklangan mahsulot rasmlari
```

## Click va Payme'ni haqiqiy productionga ulash

Hozirda `orders/payments.py` **demo/sandbox** rejimida ishlaydi — `settings.py`
dagi `CLICK_*` va `PAYME_*` qiymatlari haqiqiy emas. Haqiqiy to'lovni ishga
tushirish uchun:

1. **Click** — https://merchant.click.uz da ro'yxatdan o'ting, `MERCHANT_ID`,
   `SERVICE_ID`, `SECRET_KEY` oling → `settings.py`ga qo'ying
2. **Payme** — https://merchant.payme.uz da ro'yxatdan o'ting, `MERCHANT_ID`
   va kalitni oling
3. `orders/payment_webhooks.py` faylidagi `click_webhook` va `payme_webhook`
   funksiyalarini rasmiy hujjatlarga (https://docs.click.uz,
   https://developer.help.paycom.uz) asosan to'liq implementatsiya qiling
   (imzo tekshiruvi, tranzaksiya holatlari)
4. Ularni `orders/urls.py`ga ulang va Click/Payme kabinetida webhook
   manzilingizni ro'yxatdan o'tkazing

## Yangi til qo'shish yoki tarjimani yangilash

```bash
# Yangi matnlarni .po fayllarga chiqarish
python manage.py makemessages -l ru -l en

# locale/ru/LC_MESSAGES/django.po va locale/en/LC_MESSAGES/django.po
# fayllarida msgstr qatorlarini tahrirlang

# Kompilyatsiya qilish
python manage.py compilemessages
```

## Mahsulot qo'shish

Admin panelga kiring (`/uz/admin/`) → **Mahsulotlar** → **Qo'shish**. Har bir
mahsulot uchun UZ/RU/EN nom va tavsifni to'ldiring — sayt avtomatik ravishda
foydalanuvchi tanlagan tilga mos matnni ko'rsatadi.

## Texnologiyalar

- Django 5.2 (backend, i18n, admin)
- SQLite (development uchun; productionda PostgreSQL tavsiya etiladi)
- Leaflet.js + OpenStreetMap (xarita)
- Vanilla JS (AJAX savat, tracking poll)
- CSS custom properties (dizayn tizimi)
