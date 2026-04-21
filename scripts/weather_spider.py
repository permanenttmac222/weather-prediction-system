import re
import time
import os
import requests
from bs4 import BeautifulSoup

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
import sys
if os.path.exists(BASE_DIR):
    sys.path.append(BASE_DIR)

import django
from datetime import datetime, timedelta

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'weather_visualization.settings')
django.setup()

from weather.models import WeathersData

# Chinese to English city name mapping
CITY_NAME_MAP = {
    '北京': 'Beijing',
    '上海': 'Shanghai',
    '广州': 'Guangzhou',
    '深圳': 'Shenzhen',
    '成都': 'Chengdu',
    '重庆': 'Chongqing',
    '西安': 'Xi\'an',
    '延安': 'Yan\'an',
    '武汉': 'Wuhan',
    '南京': 'Nanjing',
    '杭州': 'Hangzhou',
    '天津': 'Tianjin',
    '青岛': 'Qingdao',
    '长沙': 'Changsha',
    '沈阳': 'Shenyang',
    '哈尔滨': 'Harbin'
}

# Chinese to English weather description mapping
WEATHER_DESC_MAP = {
    '晴': 'Sunny',
    '多云': 'Cloudy',
    '阴': 'Overcast',
    '小雨': 'Light Rain',
    '中雨': 'Moderate Rain',
    '大雨': 'Heavy Rain',
    '大暴雨': 'Heavy Rainstorm',
    '雷阵雨': 'Thunderstorm',
    '阵雨': 'Shower',
    '雾': 'Fog',
    '霾': 'Haze',
    '浮尘': 'Dust',
    '多云转晴': 'Cloudy to Sunny',
    '晴转多云': 'Sunny to Cloudy',
    '阴转多云': 'Overcast to Cloudy',
    '多云转阴': 'Cloudy to Overcast',
    '雷阵雨转多云': 'Thunderstorm to Cloudy',
    '多云转雷阵雨': 'Cloudy to Thunderstorm',
    '小雨转多云': 'Light Rain to Cloudy',
    '多云转小雨': 'Cloudy to Light Rain',
    '中雨转小雨': 'Moderate Rain to Light Rain',
    '小雨转中雨': 'Light Rain to Moderate Rain',
    '大雨转中雨': 'Heavy Rain to Moderate Rain',
    '中雨转大雨': 'Moderate Rain to Heavy Rain',
    '雷阵雨转中雨': 'Thunderstorm to Moderate Rain',
    '中雨转雷阵雨': 'Moderate Rain to Thunderstorm',
    '小雨转晴': 'Light Rain to Sunny',
    '晴转小雨': 'Sunny to Light Rain',
    '中雨转晴': 'Moderate Rain to Sunny',
    '晴转中雨': 'Sunny to Moderate Rain',
    '大雨转晴': 'Heavy Rain to Sunny',
    '晴转大雨': 'Sunny to Heavy Rain',
    '雷阵雨转晴': 'Thunderstorm to Sunny',
    '晴转雷阵雨': 'Sunny to Thunderstorm',
    '阵雨转晴': 'Shower to Sunny',
    '晴转阵雨': 'Sunny to Shower',
    '多云转阵雨': 'Cloudy to Shower',
    '阵雨转多云': 'Shower to Cloudy',
    '阴转小雨': 'Overcast to Light Rain',
    '小雨转阴': 'Light Rain to Overcast',
    '阴转中雨': 'Overcast to Moderate Rain',
    '中雨转阴': 'Moderate Rain to Overcast',
    '阴转大雨': 'Overcast to Heavy Rain',
    '大雨转阴': 'Heavy Rain to Overcast',
    '阴转雷阵雨': 'Overcast to Thunderstorm',
    '雷阵雨转阴': 'Thunderstorm to Overcast',
    '阴转阵雨': 'Overcast to Shower',
    '阵雨转阴': 'Shower to Overcast',
    '多云转中雨': 'Cloudy to Moderate Rain',
    '中雨转多云': 'Moderate Rain to Cloudy',
    '多云转大雨': 'Cloudy to Heavy Rain',
    '大雨转多云': 'Heavy Rain to Cloudy',
    '小雨转中雨': 'Light Rain to Moderate Rain',
    '中雨转小雨': 'Moderate Rain to Light Rain',
    '小雨转大雨': 'Light Rain to Heavy Rain',
    '大雨转小雨': 'Heavy Rain to Light Rain',
    '中雨转大雨': 'Moderate Rain to Heavy Rain',
    '大雨转中雨': 'Heavy Rain to Moderate Rain',
    '雷阵雨转中雨': 'Thunderstorm to Moderate Rain',
    '中雨转雷阵雨': 'Moderate Rain to Thunderstorm',
    '雷阵雨转大雨': 'Thunderstorm to Heavy Rain',
    '大雨转雷阵雨': 'Heavy Rain to Thunderstorm',
    '阵雨转小雨': 'Shower to Light Rain',
    '小雨转阵雨': 'Light Rain to Shower',
    '阵雨转中雨': 'Shower to Moderate Rain',
    '中雨转阵雨': 'Moderate Rain to Shower',
    '阵雨转大雨': 'Shower to Heavy Rain',
    '大雨转阵雨': 'Heavy Rain to Shower',
    '多云转阴': 'Cloudy to Overcast',
    '阴转多云': 'Overcast to Cloudy',
    '多云转晴': 'Cloudy to Sunny',
    '晴转多云': 'Sunny to Cloudy',
    '阴转晴': 'Overcast to Sunny',
    '晴转阴': 'Sunny to Overcast',
    '多云转雷阵雨': 'Cloudy to Thunderstorm',
    '雷阵雨转多云': 'Thunderstorm to Cloudy',
    '阴转雷阵雨': 'Overcast to Thunderstorm',
    '雷阵雨转阴': 'Thunderstorm to Overcast',
    '晴转雷阵雨': 'Sunny to Thunderstorm',
    '雷阵雨转晴': 'Thunderstorm to Sunny',
    '多云转阵雨': 'Cloudy to Shower',
    '阵雨转多云': 'Shower to Cloudy',
    '阴转阵雨': 'Overcast to Shower',
    '阵雨转阴': 'Shower to Overcast',
    '晴转阵雨': 'Sunny to Shower',
    '阵雨转晴': 'Shower to Sunny',
    '多云转小雨': 'Cloudy to Light Rain',
    '小雨转多云': 'Light Rain to Cloudy',
    '阴转小雨': 'Overcast to Light Rain',
    '小雨转阴': 'Light Rain to Overcast',
    '晴转小雨': 'Sunny to Light Rain',
    '小雨转晴': 'Light Rain to Sunny',
    '多云转中雨': 'Cloudy to Moderate Rain',
    '中雨转多云': 'Moderate Rain to Cloudy',
    '阴转中雨': 'Overcast to Moderate Rain',
    '中雨转阴': 'Moderate Rain to Overcast',
    '晴转中雨': 'Sunny to Moderate Rain',
    '中雨转晴': 'Moderate Rain to Sunny',
    '多云转大雨': 'Cloudy to Heavy Rain',
    '大雨转多云': 'Heavy Rain to Cloudy',
    '阴转大雨': 'Overcast to Heavy Rain',
    '大雨转阴': 'Heavy Rain to Overcast',
    '晴转大雨': 'Sunny to Heavy Rain',
    '大雨转晴': 'Heavy Rain to Sunny',
    '雾转晴': 'Fog to Sunny',
    '晴转雾': 'Sunny to Fog',
    '雾转阴': 'Fog to Overcast',
    '阴转雾': 'Overcast to Fog',
    '雾转多云': 'Fog to Cloudy',
    '多云转雾': 'Cloudy to Fog',
    '霾转晴': 'Haze to Sunny',
    '晴转霾': 'Sunny to Haze',
    '霾转阴': 'Haze to Overcast',
    '阴转霾': 'Overcast to Haze',
    '霾转多云': 'Haze to Cloudy',
    '多云转霾': 'Cloudy to Haze',
    '霾转雾': 'Haze to Fog',
    '雾转霾': 'Fog to Haze',
    '晴转浮尘': 'Sunny to Dust',
    '浮尘转晴': 'Dust to Sunny',
    '霾转浮尘': 'Haze to Dust',
    '浮尘转霾': 'Dust to Haze'
}

# Chinese to English wind direction mapping
WIND_DIR_MAP = {
    '东风': 'East Wind',
    '南风': 'South Wind',
    '西风': 'West Wind',
    '北风': 'North Wind',
    '东北风': 'Northeast Wind',
    '东南风': 'Southeast Wind',
    '西南风': 'Southwest Wind',
    '西北风': 'Northwest Wind',
    '东风转东北风': 'East Wind to Northeast Wind',
    '东北风转东风': 'Northeast Wind to East Wind',
    '东风转东南风': 'East Wind to Southeast Wind',
    '东南风转东风': 'Southeast Wind to East Wind',
    '南风转东南风': 'South Wind to Southeast Wind',
    '东南风转南风': 'Southeast Wind to South Wind',
    '南风转西南风': 'South Wind to Southwest Wind',
    '西南风转南风': 'Southwest Wind to South Wind',
    '西风转西南风': 'West Wind to Southwest Wind',
    '西南风转西风': 'Southwest Wind to West Wind',
    '西风转西北风': 'West Wind to Northwest Wind',
    '西北风转西风': 'Northwest Wind to West Wind',
    '北风转西北风': 'North Wind to Northwest Wind',
    '西北风转北风': 'Northwest Wind to North Wind',
    '北风转东北风': 'North Wind to Northeast Wind',
    '东北风转北风': 'Northeast Wind to North Wind',
    '西南风转西北风': 'Southwest Wind to Northwest Wind',
    '西北风转西南风': 'Northwest Wind to Southwest Wind',
    '东北风转西北风': 'Northeast Wind to Northwest Wind',
    '西北风转东北风': 'Northwest Wind to Northeast Wind',
    '东北风转西南风': 'Northeast Wind to Southwest Wind',
    '西南风转东北风': 'Southwest Wind to Northeast Wind',
    '东南风转西南风': 'Southeast Wind to Southwest Wind',
    '西南风转东南风': 'Southwest Wind to Southeast Wind',
    '东南风转西北风': 'Southeast Wind to Northwest Wind',
    '西北风转东南风': 'Northwest Wind to Southeast Wind',
    '无持续风向': 'No Persistent Wind Direction'
}

CITIES = [
    {'name': '北京', 'province': '北京'},
    {'name': '上海', 'province': '上海'},
    {'name': '广州', 'province': '广东'},
    {'name': '深圳', 'province': '广东'},
    {'name': '成都', 'province': '四川'},
    {'name': '重庆', 'province': '重庆'},
    {'name': '西安', 'province': '陕西'},
    {'name': '延安', 'province': '陕西'},
    {'name': '武汉', 'province': '湖北'},
    {'name': '南京', 'province': '江苏'},
    {'name': '杭州', 'province': '浙江'},
    {'name': '天津', 'province': '天津'},
    {'name': '青岛', 'province': '山东'},
    {'name': '长沙', 'province': '湖南'},
    {'name': '沈阳', 'province': '辽宁'},
    {'name': '哈尔滨', 'province': '黑龙江'},
]

headers = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36"
}

def clean_numeric_value(value_str):
    """Clean numeric data, remove units and convert to float"""
    try:
        if value_str and value_str != '-':
            match = re.search(r'([-+]?\d*\.?\d+)', value_str.strip())
            if match:
                return float(match.group(1))
        return None
    except:
        return None

def clean_wind_speed(wind_str):
    """Process wind speed data"""
    try:
        if '<3' in wind_str:
            return 2.0
        match = re.search(r'(\d+)', wind_str)
        if match:
            return float(match.group(1))
        return None
    except:
        return None

def scrape_city_data(city):
    """Scrape weather data for a single city"""
    try:
        city_name = city['name']
        province = city['province']
        url = f"https://lishidata.com/area/{province}/{city_name}.html"
        print(f"\nScraping: {city_name}")

        # Calculate date 6 months ago
        six_months_ago = datetime.now() - timedelta(days=180)

        resp = requests.get(url, headers=headers, timeout=15)
        resp.encoding = 'utf-8'
        soup = BeautifulSoup(resp.text, 'html.parser')

        tables = soup.find_all('div', class_='table-responsive')
        if len(tables) < 2:
            print(f"{city_name}: No data found")
            return

        trs = tables[1].find('tbody').find_all('tr')
        success = 0

        for tr in trs:
            tds = tr.find_all('td')
            if len(tds) < 13:
                continue

            date_str = tds[0].text.strip()
            max_temp = clean_numeric_value(tds[1].text)
            min_temp = clean_numeric_value(tds[2].text)
            temp_diff = clean_numeric_value(tds[3].text)
            avg_temp = clean_numeric_value(tds[4].text)
            avg_hum = clean_numeric_value(tds[5].text)
            air = tds[6].text.strip()
            wind = tds[7].text.strip()
            rainfall = tds[8].text.strip() if tds[8].text.strip() != '-' else None
            aqi = tds[12].text.strip()

            wind_parts = wind.split()
            wind_direction = wind_parts[0] if len(wind_parts) > 0 else ""
            wind_speed = clean_wind_speed(wind_parts[1]) if len(wind_parts) > 1 else None

            if not all([max_temp, min_temp, avg_temp, avg_hum, wind_speed]):
                continue

            try:
                collection_time = datetime.strptime(date_str, '%Y-%m-%d')
                # Skip data older than 6 months
                if collection_time < six_months_ago:
                    continue
            except:
                continue

            # Use English city name for storage
            english_city_name = CITY_NAME_MAP.get(city_name, city_name)
            
            # Convert Chinese weather description to English
            english_air_quality = WEATHER_DESC_MAP.get(air, air)
            
            # Convert Chinese wind direction to English
            english_wind_direction = WIND_DIR_MAP.get(wind_direction, wind_direction)

            WeathersData.objects.update_or_create(
                collection_time=collection_time,
                city=english_city_name,
                defaults={
                    'temperature_max': max_temp,
                    'temperature_min': min_temp,
                    'temperature_diff': temp_diff,
                    'temperature_avg': avg_temp,
                    'humidity': avg_hum,
                    'air_quality': english_air_quality,
                    'wind_speed': wind_speed,
                    'wind_direction': english_wind_direction,
                    'rainfall': rainfall,
                    'aqi': aqi,
                    'description': f"{english_city_name} {date_str} Temperature {max_temp}/{min_temp}℃, {english_air_quality}, {english_wind_direction}"
                }
            )
            success += 1

        print(f"✅ {city_name} completed, saved {success} records")

    except Exception as e:
        print(f"❌ {city_name} error: {str(e)}")

def scrape_weather_data():
    """Scrape weather data for all cities"""
    print("======== Starting weather data scraping ========")
    for city in CITIES:
        scrape_city_data(city)
        time.sleep(1)

if __name__ == "__main__":
    scrape_weather_data()
