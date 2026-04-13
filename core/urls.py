
from django.contrib import admin
from django.urls import path,include
from django.conf import settings
from django.conf.urls.static import static

urlpatterns = [
    path('admin/', admin.site.urls),
    path('api/',include('movie.urls')),
    path('api/auth/',include('user.urls')),
    
    #Google ucun 
    
    path('accounts/',include('allauth.urls')),
    path('api/auth/social/',include('dj_rest_auth.registration.urls')),
]+static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
