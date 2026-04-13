# Django REST Framework — Google ilə Login/Register Təlimatı

Bu təlimat Django REST Framework layihəsinə Google OAuth ilə giriş və qeydiyyat funksiyasını əlavə etməyi addım-addım izah edir.

---

## Tələblər

- Django layihəsi qurulmuş olmalıdır
- `djangorestframework` və `rest_framework.authtoken` quraşdırılmış olmalıdır
- `INSTALLED_APPS`-da `rest_framework` və `rest_framework.authtoken` olmalıdır

---

## Addım 1 — Lazımi paketləri quraşdır

Terminalda aşağıdakı əmri çalıştır:

```bash
pip install django-allauth dj-rest-auth requests PyJWT cryptography
```

### Paketlərin izahı:

| Paket | Nə üçün lazımdır? |
|---|---|
| `django-allauth` | Google ilə bağlantını idarə edir |
| `dj-rest-auth` | Bunu REST API-yə çevirir |
| `requests` | HTTP sorğuları üçün |
| `PyJWT` | Google-un JWT tokenlərini oxumaq üçün |
| `cryptography` | Kriptoqrafik əməliyyatlar üçün |

---

## Addım 2 — Google Cloud Console — Credentials almaq

1. [console.cloud.google.com](https://console.cloud.google.com) saytına daxil ol
2. Yeni proje yarat (məs. `Kino Movie`)
3. Sol menyudan **APIs & Services** → **Credentials** keç
4. Sarı xəbərdarlıqdakı **"Configure consent screen"** düyməsinə bas

### Consent Screen konfiqurasiyası:

**App Information:**
- App name: layihənin adını yaz (məs. `Kino Movie`)
- User support email: öz emailini seç
- Next bas

**Audience:**
- **External** seç (istənilən Google hesabı olan istifadəçi daxil ola bilsin)
- Next bas

**Contact Information:**
- Email avtomatik doldurulur
- Next bas

**Finish:**
- Razılaşma işarələnir
- Continue → Create bas

### OAuth Client ID yaratmaq:

1. **"Create OAuth client"** düyməsinə bas
2. Application type: **Web application** seç
3. Name: `Kino Movie Web Client` yaz
4. **Authorized JavaScript origins** → Add URI → `http://localhost:8000`
5. **Authorized redirect URIs** → Add URI → `http://localhost:8000/accounts/google/login/callback/`
6. **Create** bas

> **Diqqət:** Yaranandan sonra **Client ID** və **Client Secret**-i mütləq saxla. Pəncərəni bağladıqdan sonra Client Secret bir daha görünməyəcək!

---

## Addım 3 — settings.py konfiqurasiyası

`INSTALLED_APPS`-a aşağıdakı əlavələri et:

```python
INSTALLED_APPS = [
    'django.contrib.admin',
    'django.contrib.auth',
    'django.contrib.contenttypes',
    'django.contrib.sessions',
    'django.contrib.messages',
    'django.contrib.staticfiles',
    'rest_framework',
    'rest_framework.authtoken',
    # ... digər applar ...

    # Google login üçün əlavə olunanlar
    'django.contrib.sites',
    'allauth',
    'allauth.account',
    'allauth.socialaccount',
    'allauth.socialaccount.providers.google',
    'dj_rest_auth',
    'dj_rest_auth.registration',
]
```

`MIDDLEWARE`-ə aşağıdakı sətri **əlavə et** (sonuna):

```python
MIDDLEWARE = [
    # ... mövcud middleware-lər ...
    'allauth.account.middleware.AccountMiddleware',  # əlavə edildi
]
```

Faylın **ən sonuna** bu konfiqurasiyaları əlavə et:

```python
SITE_ID = 1

SOCIALACCOUNT_PROVIDERS = {
    'google': {
        'SCOPE': ['profile', 'email'],
        'AUTH_PARAMS': {'access_type': 'online'},
    }
}

ACCOUNT_EMAIL_VERIFICATION = 'none'
```

### İzah:

| Parametr | İzahı |
|---|---|
| `SITE_ID = 1` | allauth-un hansı sayta aid olduğunu bilməsi üçün |
| `SCOPE` | Google-dan hansı məlumatları almaq istədiyimiz (profil və email) |
| `AUTH_PARAMS` | Google ilə əlaqə parametrləri |
| `ACCOUNT_EMAIL_VERIFICATION = 'none'` | Email doğrulamasını söndürür (test üçün) |

---

## Addım 4 — urls.py konfiqurasiyası

`core/urls.py` faylına aşağıdakı URL-ləri əlavə et:

```python
from django.contrib import admin
from django.urls import path, include
from django.conf import settings
from django.conf.urls.static import static

urlpatterns = [
    path('admin/', admin.site.urls),
    # ... mövcud URL-lər ...

    # Google login üçün əlavə olunanlar
    path('accounts/', include('allauth.urls')),
    path('api/auth/social/', include('dj_rest_auth.registration.urls')),
] + static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
```

### İzah:

| URL | İzahı |
|---|---|
| `accounts/` | allauth-un bütün URL-lərini aktivləşdirir (Google login də daxil) |
| `api/auth/social/` | Social qeydiyyat üçün REST endpoint |

---

## Addım 5 — Migration

```bash
python manage.py migrate
```

`allauth` öz cədvəllərini (social accounts, sites və s.) verilənlər bazasına əlavə edir.

---

## Addım 6 — Superuser yarat (əgər yoxdursa)

```bash
python manage.py createsuperuser
```

Ad, email və şifrəni doldur.

---

## Addım 7 — Admin paneldən Google Social App əlavə et

1. Serveri başlat: `python manage.py runserver`
2. `http://localhost:8000/admin/` — admin panelə gir
3. Sol menyuda **Social Accounts** → **Social applications** → **Add** bas
4. Belə doldur:

| Sahə | Dəyər |
|---|---|
| Provider | Google |
| Name | Google |
| Client ID | Google Console-dan aldığın Client ID |
| Secret key | Google Console-dan aldığın Client Secret |
| Sites | `example.com`-u seçib → oxu ilə sağa keçir |

5. **Save** bas

---

## Addım 8 — Test et

Brauzerdə aç:

```
http://localhost:8000/accounts/google/login/
```

**"Sign In Via Google"** səhifəsi açılmalıdır. **Continue** basaraq Google hesabınla daxil ola bilərsən.

> **Qeyd:** Login-dən sonra `/accounts/profile/` URL-inə yönləndiriləcək və 404 xətası görünəcək. Bu normaldır — çünki frontend hələ qurulmayıb. Əsas odur ki, Google login prosesi işləyir.

---

## Axın — necə işləyir?

```
İstifadəçi /accounts/google/login/ URL-inə daxil olur
        ↓
Google-un login səhifəsinə yönləndirilir
        ↓
İstifadəçi Google hesabı ilə daxil olur
        ↓
Google /accounts/google/login/callback/ URL-inə yönləndirir
        ↓
allauth istifadəçini tapır və ya yeni hesab yaradır
        ↓
İstifadəçi daxil olur
```

---

## Quraşdırılan bütün paketlər

```bash
pip install djangorestframework django-cors-headers django-filter django-allauth dj-rest-auth requests PyJWT cryptography
```
