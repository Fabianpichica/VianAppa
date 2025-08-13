from django.urls import path
from . import views
from django.contrib.auth.views import LogoutView

urlpatterns = [
    path('', views.landing_page, name='landing_page'),
    path('register/', views.register, name='register'),
    path('register/parqueadero/', views.parqueadero_register, name='parqueadero_register'),
    path('parqueadero/dashboard/', views.parqueadero_dashboard, name='parqueadero_dashboard'),
    path('login/', views.login_view, name='login'),
    path('mapa/', views.mapa, name='mapa'),
    path('mis_datos/', views.mis_datos, name='mis_datos'),
    path('logout/', LogoutView.as_view(next_page='landing_page'), name='logout'),
    path('parqueadero/login/', views.parqueadero_login, name='parqueadero_login'),
    path('reservar/<int:parqueadero_id>/', views.reservar, name='reservar'),
]
