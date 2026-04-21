from django.db import models

# Create your models here.

class WeatherPrediction(models.Model):
    """Weather prediction data model"""
    
    # Basic information
    prediction_time = models.DateField(verbose_name='Prediction Date')
    city = models.CharField(max_length=50, verbose_name='City')
    created_at = models.DateTimeField(auto_now_add=True, verbose_name='Created At')
    
    # Temperature prediction
    temperature_max = models.DecimalField(max_digits=5, decimal_places=1, verbose_name='Predicted Max Temperature(℃)')
    temperature_min = models.DecimalField(max_digits=5, decimal_places=1, verbose_name='Predicted Min Temperature(℃)')
    temperature_avg = models.DecimalField(max_digits=5, decimal_places=1, verbose_name='Predicted Avg Temperature(℃)')
    
    # Other weather predictions
    humidity = models.DecimalField(max_digits=5, decimal_places=1, verbose_name='Predicted Humidity(%)')
    rainfall_probability = models.DecimalField(max_digits=5, decimal_places=2, verbose_name='Rainfall Probability')
    rainfall_amount = models.DecimalField(max_digits=5, decimal_places=1, null=True, blank=True, verbose_name='Predicted Rainfall(mm)')
    
    # Air quality prediction
    aqi_prediction = models.IntegerField(verbose_name='Predicted Air Quality Index')
    air_quality_prediction = models.CharField(max_length=50, verbose_name='Predicted Air Quality Level')
    
    # Prediction accuracy evaluation
    temperature_accuracy = models.DecimalField(max_digits=5, decimal_places=2, null=True, blank=True, verbose_name='Temperature Prediction Accuracy')
    humidity_accuracy = models.DecimalField(max_digits=5, decimal_places=2, null=True, blank=True, verbose_name='Humidity Prediction Accuracy')
    rainfall_accuracy = models.DecimalField(max_digits=5, decimal_places=2, null=True, blank=True, verbose_name='Rainfall Prediction Accuracy')
    aqi_accuracy = models.DecimalField(max_digits=5, decimal_places=2, null=True, blank=True, verbose_name='Air Quality Prediction Accuracy')

    class Meta:
        db_table = 'weather_predictions'
        verbose_name = 'Weather Prediction'
        verbose_name_plural = 'Weather Predictions'
        # Ensure only one prediction record per city per day
        unique_together = ['prediction_time', 'city']
        # Order by prediction time in descending order
        ordering = ['-prediction_time']

    def __str__(self):
        return f"{self.city} - {self.prediction_time} Prediction"

    def calculate_accuracy(self, actual_data):
        """Calculate prediction accuracy"""
        if actual_data:
            # Calculate temperature prediction accuracy
            temp_diff = abs(float(self.temperature_avg) - float(actual_data.temperature_avg))
            self.temperature_accuracy = max(0, 100 - (temp_diff * 5))  # Deduct 5 points for each degree difference

            # Calculate humidity prediction accuracy
            humidity_diff = abs(float(self.humidity) - float(actual_data.humidity))
            self.humidity_accuracy = max(0, 100 - humidity_diff)  # Deduct 1 point for each percentage difference

            # Calculate rainfall prediction accuracy
            if self.rainfall_amount and actual_data.rainfall:
                rainfall_diff = abs(float(self.rainfall_amount) - float(actual_data.rainfall))
                self.rainfall_accuracy = max(0, 100 - (rainfall_diff * 10))  # Deduct 10 points for each mm difference

            # Calculate air quality prediction accuracy
            aqi_diff = abs(self.aqi_prediction - int(actual_data.aqi))
            self.aqi_accuracy = max(0, 100 - (aqi_diff / 2))  # Deduct 1 point for every 2 index difference

            self.save()
