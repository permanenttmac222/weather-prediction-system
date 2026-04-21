from django.db import models

class WeathersData(models.Model):
    """Weather data model"""
    
    # Basic information
    collection_time = models.DateField(verbose_name='Collection Date')
    city = models.CharField(max_length=50, verbose_name='City')
    
    # Temperature related
    temperature_max = models.DecimalField(max_digits=5, decimal_places=1, verbose_name='Max Temperature(℃)')
    temperature_min = models.DecimalField(max_digits=5, decimal_places=1, verbose_name='Min Temperature(℃)')
    temperature_diff = models.DecimalField(max_digits=5, decimal_places=1, verbose_name='Temperature Difference(℃)')
    temperature_avg = models.DecimalField(max_digits=5, decimal_places=1, verbose_name='Avg Temperature(℃)')
    
    # Other weather data
    humidity = models.DecimalField(max_digits=5, decimal_places=1, verbose_name='Humidity(%)')
    air_quality = models.CharField(max_length=50, verbose_name='Air Quality')
    wind_speed = models.DecimalField(max_digits=5, decimal_places=1, verbose_name='Wind Speed(m/s)')
    wind_direction = models.CharField(max_length=50, verbose_name='Wind Direction')
    rainfall = models.CharField(max_length=50, null=True, blank=True, verbose_name='Rainfall(mm)')
    aqi = models.CharField(max_length=50, verbose_name='Air Quality Index')
    
    # Description information
    description = models.TextField(verbose_name='Weather Description')

    class Meta:
        db_table = 'weathers_data'
        verbose_name = 'Weather Data'
        verbose_name_plural = 'Weather Data'
        # Ensure only one record per city per day
        unique_together = [('collection_time', 'city')]
        # Order by time in descending order
        ordering = ['-collection_time']

    def __str__(self):
        return f"{self.city} - {self.collection_time} - Max Temp {self.temperature_max}℃"
