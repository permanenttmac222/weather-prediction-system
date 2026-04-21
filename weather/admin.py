from django.contrib import admin
from .models import WeathersData

@admin.register(WeathersData)
class WeathersDataAdmin(admin.ModelAdmin):
    list_display = ['collection_time', 'city', 'temperature_max', 'temperature_min', 
                   'temperature_avg', 'humidity', 'air_quality', 'wind_speed', 'wind_direction']
    list_filter = ['city', 'collection_time', 'air_quality']
    search_fields = ['city', 'description']
    date_hierarchy = 'collection_time'
    list_per_page = 20
