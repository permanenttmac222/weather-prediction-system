from django.urls import path
from . import views

urlpatterns = [
    path('analysis/', views.prediction_analysis, name='prediction_analysis'),
    path('analyze/<str:city>/', views.analyze_weather, name='analyze_weather'),
] 