from django.shortcuts import render
from django.http import JsonResponse
from django.db.models import Max
from .models import WeathersData
from datetime import datetime, timedelta
from django.contrib.admin.views.decorators import staff_member_required
import re  # Add regex module

# Create your views here.

def get_cities(request):
    """Get all cities list"""
    cities = WeathersData.objects.values_list('city', flat=True).distinct()
    # Convert to list, remove duplicates, sort alphabetically
    unique_cities = sorted(list(set(cities)))
    return JsonResponse(unique_cities, safe=False)

def get_latest_weather(request):
    """Get latest weather data for all cities"""
    latest_data = []
    for city in WeathersData.objects.values_list('city', flat=True).distinct():
        data = WeathersData.objects.filter(city=city).order_by('-collection_time').first()
        if data:
            latest_data.append({
                'city': data.city,
                'collection_time': data.collection_time.strftime('%Y-%m-%d'),
                'temperature_avg': data.temperature_avg,
                'humidity': data.humidity,
                'air_quality': data.air_quality
            })
    return JsonResponse(latest_data, safe=False)

def get_weather_data(request, city):
    """Get weather data for specified city"""
    # Get data for the last 30 days
    end_date = datetime.now()
    start_date = end_date - timedelta(days=30)
    
    data = WeathersData.objects.filter(
        city=city,
        collection_time__range=(start_date, end_date)
    ).order_by('collection_time')

    response_data = {
        'dates': [],
        'max_temps': [],
        'min_temps': [],
        'avg_temps': [],
        'humidity': [],
        'rainfall': [],
        'aqi': []
    }

    for record in data:
        response_data['dates'].append(record.collection_time.strftime('%Y-%m-%d'))
        response_data['max_temps'].append(float(record.temperature_max))
        response_data['min_temps'].append(float(record.temperature_min))
        response_data['avg_temps'].append(float(record.temperature_avg))
        response_data['humidity'].append(float(record.humidity))
        
        # Process rainfall data, extract numeric part
        if record.rainfall:
            try:
                # Extract numbers using regex
                rainfall_match = re.search(r'(\d+(?:\.\d+)?)', record.rainfall)
                rainfall = float(rainfall_match.group(1)) if rainfall_match else 0
            except (ValueError, AttributeError):
                rainfall = 0
        else:
            rainfall = 0
        response_data['rainfall'].append(rainfall)
        
        # Process air quality index
        try:
            aqi = int(re.search(r'\d+', record.aqi).group()) if record.aqi else 0
        except (ValueError, AttributeError):
            aqi = 0
        response_data['aqi'].append(aqi)

    return JsonResponse(response_data)

@staff_member_required
def dashboard(request):
    """Admin dashboard homepage"""
    return render(request, 'admin/dashboard.html')
