import json
import certifi
import ssl
import urllib.parse
import urllib.request

def get_countries():
    import pycountry
    return [
        {"name": country.name, "code": country.alpha_2}
        for country in sorted(pycountry.countries, key=lambda c: c.name.lower())
    ]

def search_cities(query, country_code=None):
    params = {
        "name": query,
        "count": 100,
        "language": "en",
        "format": "json"
    }

    if country_code:
        params["countryCode"] = country_code

    url = "https://geocoding-api.open-meteo.com/v1/search?" + urllib.parse.urlencode(params)
    request = urllib.request.Request(url, headers={"User-Agent": "SKY-Weather/1.0"})

    with urllib.request.urlopen(request, timeout=20, context=ssl.create_default_context(cafile=certifi.where())) as response:
        data = json.loads(response.read())

    return data.get("results", [])
