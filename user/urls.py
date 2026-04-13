from django.urls import path
from rest_framework.authtoken.views import obtain_auth_token
from . import views
urlpatterns = [
    # path("login/",obtain_auth_token)
    path('login/',views.login_view),
    path('register/',views.register_view),
    path('logout/',views.logout_view),
    path('activate/<str:uid>/<str:token>/', views.activate_view),
    path('forgot-password/', views.forgot_password_view),
    path('reset-password/<str:uid>/<str:token>/', views.reset_password_view),

]


