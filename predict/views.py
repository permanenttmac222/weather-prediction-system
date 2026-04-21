from django.shortcuts import render
from django.http import JsonResponse
from django.contrib.admin.views.decorators import staff_member_required
from .models import WeatherPrediction
from weather.models import WeathersData
from datetime import datetime, timedelta, date
import numpy as np
from sklearn.linear_model import LinearRegression
import pandas as pd
import re

# Create your views here.

@staff_member_required
def prediction_analysis(request):
    """Prediction analysis page"""
    return render(request, 'admin/prediction_analysis.html')

@staff_member_required
def analyze_weather(request, city):
    """Perform weather prediction"""
    try:
        # Get tomorrow's date
        prediction_date = date.today() + timedelta(days=1)
        
        # Get historical data (needed regardless of cache)
        end_date = date.today()
        start_date = end_date - timedelta(days=30)
        historical_data = WeathersData.objects.filter(
            city=city,
            collection_time__range=(start_date, end_date)
        ).order_by('collection_time')

        if not historical_data:
            return JsonResponse({
                'error': 'Insufficient historical data for prediction'
            }, status=400)

        # Prepare historical data
        dates = [(d.collection_time - start_date).days for d in historical_data]
        temps = [float(d.temperature_avg) for d in historical_data]
        temps_max = [float(d.temperature_max) for d in historical_data]
        temps_min = [float(d.temperature_min) for d in historical_data]
        humidity = [float(d.humidity) for d in historical_data]
        
        # Process historical rainfall data
        rainfall_data = []
        for d in historical_data:
            try:
                if d.rainfall:
                    rainfall_match = re.search(r'(\d+(?:\.\d+)?)', d.rainfall)
                    if rainfall_match:
                        rainfall_data.append(float(rainfall_match.group(1)))
                    else:
                        rainfall_data.append(0)
                else:
                    rainfall_data.append(0)
            except (ValueError, AttributeError):
                rainfall_data.append(0)

        # Process historical AQI data
        aqi_data = []
        for d in historical_data:
            try:
                if d.aqi:
                    aqi_match = re.search(r'\d+', d.aqi)
                    if aqi_match:
                        aqi_data.append(int(aqi_match.group()))
                    else:
                        aqi_data.append(None)
                else:
                    aqi_data.append(None)
            except (ValueError, AttributeError):
                aqi_data.append(None)

        # Check if prediction data already exists for this city and date
        existing_prediction = WeatherPrediction.objects.filter(
            city=city,
            prediction_time=prediction_date
        ).first()
        
        if existing_prediction:
            # If prediction data already exists, return prediction data and historical data
            return JsonResponse({
                'prediction': {
                    'prediction_time': existing_prediction.prediction_time.strftime('%Y-%m-%d'),
                    'temperature_avg': round(float(existing_prediction.temperature_avg), 1),
                    'temperature_max': round(float(existing_prediction.temperature_max), 1),
                    'temperature_min': round(float(existing_prediction.temperature_min), 1),
                    'humidity': round(float(existing_prediction.humidity), 1),
                    'rainfall_probability': round(float(existing_prediction.rainfall_probability) * 100, 1),
                    'rainfall_amount': float(existing_prediction.rainfall_amount) if existing_prediction.rainfall_amount else None,
                    'aqi_prediction': existing_prediction.aqi_prediction,
                    'air_quality': existing_prediction.air_quality_prediction
                },
                'historical': {
                    'dates': [d.collection_time.strftime('%Y-%m-%d') for d in historical_data],
                    'temps': temps,
                    'humidity': humidity,
                    'rainfall': rainfall_data,
                    'aqi': aqi_data
                },
                'is_cached': True
            })

        # If no prediction data exists, perform new prediction
        # Use multiple linear regression for prediction
        X = np.array(dates).reshape(-1, 1)
        
        # Predict average temperature
        temp_model = LinearRegression()
        temp_model.fit(X, temps)
        next_day = len(dates)
        predicted_temp = temp_model.predict([[next_day]])[0]

        # Predict maximum temperature
        temp_max_model = LinearRegression()
        temp_max_model.fit(X, temps_max)
        predicted_temp_max = temp_max_model.predict([[next_day]])[0]

        # Predict minimum temperature
        temp_min_model = LinearRegression()
        temp_min_model.fit(X, temps_min)
        predicted_temp_min = temp_min_model.predict([[next_day]])[0]

        # Predict humidity
        humidity_model = LinearRegression()
        humidity_model.fit(X, humidity)
        predicted_humidity = humidity_model.predict([[next_day]])[0]

        # Predict rainfall probability
        rainfall_prob_model = LinearRegression()
        rainfall_prob_model.fit(X, rainfall_data)
        predicted_rainfall_prob = rainfall_prob_model.predict([[next_day]])[0] / 100

        # Predict AQI
        aqi_model = LinearRegression()
        aqi_model.fit(X, aqi_data)
        predicted_aqi = aqi_model.predict([[next_day]])[0]

        # Get latest weather data as reference
        latest_data = historical_data.latest('collection_time')
        
        # Process rainfall data, extract numeric part
        rainfall_amount = None
        if latest_data.rainfall:
            try:
                rainfall_match = re.search(r'(\d+(?:\.\d+)?)', latest_data.rainfall)
                if rainfall_match:
                    rainfall_amount = float(rainfall_match.group(1))
            except (ValueError, AttributeError):
                pass

        # Calculate accuracy before creating prediction record
        latest_data = historical_data.latest('collection_time')

        # Process units in actual rainfall data
        actual_rainfall = 0
        if latest_data.rainfall:
            try:
                rainfall_match = re.search(r'(\d+(?:\.\d+)?)', latest_data.rainfall)
                if rainfall_match:
                    actual_rainfall = float(rainfall_match.group(1))
            except (ValueError, AttributeError):
                pass

        # Create prediction record
        prediction = WeatherPrediction.objects.create(
            prediction_time=prediction_date,
            city=city,
            temperature_avg=predicted_temp,
            temperature_max=predicted_temp_max,
            temperature_min=predicted_temp_min,
            humidity=predicted_humidity,
            rainfall_probability=predicted_rainfall_prob,
            rainfall_amount=rainfall_amount,
            aqi_prediction=predicted_aqi,
            air_quality_prediction=latest_data.air_quality,
            # Calculate and save accuracy
            temperature_accuracy=max(0, 100 - (abs(predicted_temp - float(latest_data.temperature_avg)) * 5)),  # 5 points deduction per degree difference
            humidity_accuracy=max(0, 100 - abs(predicted_humidity - float(latest_data.humidity))),  # 1 point deduction per percentage difference
            rainfall_accuracy=max(0, 100 - (abs(rainfall_amount - actual_rainfall) * 10)) if rainfall_amount is not None else None,  # 10 points deduction per mm difference
            aqi_accuracy=max(0, 100 - (abs(predicted_aqi - int(latest_data.aqi or 0)) / 2)) if latest_data.aqi else None  # 1 point deduction per 2 index difference
        )

        # Return prediction results and historical data
        return JsonResponse({
            'prediction': {
                'prediction_time': prediction.prediction_time.strftime('%Y-%m-%d'),
                'temperature_avg': round(float(prediction.temperature_avg), 1),
                'temperature_max': round(float(prediction.temperature_max), 1),
                'temperature_min': round(float(prediction.temperature_min), 1),
                'humidity': round(float(prediction.humidity), 1),
                'rainfall_probability': round(prediction.rainfall_probability * 100, 1),
                'rainfall_amount': rainfall_amount,
                'aqi_prediction': prediction.aqi_prediction,
                'air_quality': prediction.air_quality_prediction
            },
            'historical': {
                'dates': [d.collection_time.strftime('%Y-%m-%d') for d in historical_data],
                'temps': temps,
                'humidity': humidity,
                'rainfall': rainfall_data,
                'aqi': aqi_data
            },
            'is_cached': False
        })

    except Exception as e:
        return JsonResponse({
            'error': f'Error during prediction: {str(e)}'
        }, status=500)
