from django.contrib import admin

# Register your models here.
from .models import WeatherPrediction

class WeatherPredictionAdmin(admin.ModelAdmin):
    list_display = ('prediction_time', 'city', 'temperature_max', 'temperature_min', 'temperature_avg', 'humidity', 'rainfall_probability', 'rainfall_amount', 'aqi_prediction', 'air_quality_prediction', 'temperature_accuracy', 'humidity_accuracy', 'rainfall_accuracy', 'aqi_accuracy', 'created_at')
    search_fields = ('city',)
    list_filter = ('city', 'prediction_time')
    ordering = ('-prediction_time',)
    readonly_fields = ('created_at', 'temperature_accuracy', 'humidity_accuracy', 'rainfall_accuracy', 'aqi_accuracy')

    def has_add_permission(self, request):
        return False

    def has_change_permission(self, request, obj=None):
        return False

    def has_delete_permission(self, request, obj=None):
        return True  # Allow deletion

admin.site.register(WeatherPrediction, WeatherPredictionAdmin)

