import json
import certifi
import ssl
import urllib.parse
import urllib.request

def get_weather(latitude, longitude):
    params = urllib.parse.urlencode({
        "latitude": latitude,
        "longitude": longitude,
        "current": "temperature_2m,relative_humidity_2m,apparent_temperature,is_day,precipitation,weather_code,wind_speed_10m",
        "timezone": "auto"
    })
    url = "https://api.open-meteo.com/v1/forecast?" + params
    request = urllib.request.Request(url, headers={"User-Agent": "SKY-Weather/1.0"})
    with urllib.request.urlopen(request, timeout=15, context=ssl.create_default_context(cafile=certifi.where())) as response:
        data = json.loads(response.read())

    current = data["current"]
    code = current["weather_code"]

    if current["is_day"] == 0:
        scene = "night"
    elif code in (0, 1):
        scene = "sunny"
    elif code in (2, 3, 45, 48):
        scene = "cloudy"
    else:
        scene = "rainy"

    return {
        "temperature": current["temperature_2m"],
        "feels_like": current["apparent_temperature"],
        "humidity": current["relative_humidity_2m"],
        "wind": current["wind_speed_10m"],
        "weather_code": code,
        "scene": scene,
        "time": current["time"]
    }
