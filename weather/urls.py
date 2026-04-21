from django.urls import path
from . import views

urlpatterns = [
    path('dashboard/', views.dashboard, name='admin_dashboard'),
    path('api/cities/', views.get_cities, name='get_cities'),
    path('api/latest_weather/', views.get_latest_weather, name='get_latest_weather'),
    path('api/weather_data/<str:city>/', views.get_weather_data, name='get_weather_data'),
] 