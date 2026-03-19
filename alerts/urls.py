from django.urls import path
from . import views

urlpatterns = [
    path('', views.home, name='home'),
    path('register/', views.register_view, name='register'),
    path('dashboard/', views.dashboard, name='dashboard'),
    path('map/', views.map_view, name='map'),
    path('settings/', views.settings_view, name='settings'),
    path('alerts/', views.alerts_list, name='alerts_list'),
    path('about/', views.about, name='about'),
    path('donate/', views.donate, name='donate'),
    path('report/', views.report_fire, name='report_fire'),
    path('invite/', views.invite, name='invite'),
    path('patterns/', views.patterns, name='patterns'),
    path('api/update-location/', views.update_location, name='update_location'),
    path('api/geocode/', views.api_geocode, name='api_geocode'),
    path('api/incidents/', views.api_incidents, name='api_incidents'),
]
