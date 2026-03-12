from django.urls import path
from . import views

urlpatterns = [
    path('', views.home, name='home'),
    path('register/', views.register_view, name='register'),
    path('dashboard/', views.dashboard, name='dashboard'),
    path('settings/', views.settings_view, name='settings'),
    path('alerts/', views.alerts_list, name='alerts_list'),
    path('about/', views.about, name='about'),
    path('api/update-location/', views.update_location, name='update_location'),
]
