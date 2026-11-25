from django.shortcuts import render
from .forms import CityForm
from urllib.request import urlopen, Request
from urllib.parse import quote
import json
import ssl


def home_view(request):
    weather_data = None
    error_message = None

    if request.method == "POST":
        form = CityForm(request.POST)
        if form.is_valid():
            city = form.cleaned_data["city"].strip()

            try:
                # 1. Add User-Agent header to prevent API blocks
                headers = {"User-Agent": "Mozilla/5.0"}
                # 2. Bypass local SSL certificate issues during development
                context = ssl._create_unverified_context()

                geocoding_url = (
                    "https://geocoding-api.open-meteo.com/v1/search"
                    f"?name={quote(city)}&count=1&language=en&format=json"
                )
                req = Request(geocoding_url, headers=headers)
                with urlopen(req, timeout=10, context=context) as response:
                    location_data = json.loads(response.read().decode("utf-8"))

                locations = location_data.get("results", [])
                if not locations:
                    error_message = f"No results found for '{city}'. Try just the city name."
                else:
                    location = locations[0]
                    weather_url = (
                        "https://api.open-meteo.com/v1/forecast"
                        f"?latitude={location['latitude']}"
                        f"&longitude={location['longitude']}"
                        "&current=temperature_2m,relative_humidity_2m,wind_speed_10m"
                    )
                    weather_req = Request(weather_url, headers=headers)
                    with urlopen(weather_req, timeout=10, context=context) as response:
                        forecast_data = json.loads(response.read().decode("utf-8"))

                    current = forecast_data["current"]
                    weather_data = {
                        "city": location["name"],
                        "temperature": current["temperature_2m"],
                        "humidity": current["relative_humidity_2m"],
                        "wind": current["wind_speed_10m"],
                    }
            except Exception as e:
                print("WEATHER API ERROR:", repr(e))  # Check your VS Code terminal!
                weather_data = None
                error_message = "Could not fetch weather for that city. Please try again later."
    else:
        form = CityForm()

    return render(
        request,
        "Book/home.html",
        {
            "form": form,
            "weather_data": weather_data,
            "error_message": error_message,
        },
    )