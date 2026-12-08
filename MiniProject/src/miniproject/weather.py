"""Fetch the current weather for a city from the Open-Meteo API."""

from dataclasses import dataclass

import requests

GEOCODING_URL = "https://geocoding-api.open-meteo.com/v1/search"
FORECAST_URL = "https://api.open-meteo.com/v1/forecast"
TIMEOUT_SECONDS = 10


class CityNotFoundError(Exception):
    """Raised when no city matches the name the user typed."""


@dataclass
class Location:
    name: str
    country: str
    latitude: float
    longitude: float


@dataclass
class Weather:
    temperature:float
    wind_speed: float


def get_location(city: str) -> Location:
    """Turn a city name into a Location using the geocoding API."""
    params: dict[str, str | int] = {"name": city, "count": 1}
    response = requests.get(GEOCODING_URL, params=params, timeout=TIMEOUT_SECONDS)
    response.raise_for_status()
    data = response.json()
    results = data.get("results")

    if not results:
        raise CityNotFoundError(f"No city found named '{city}'")

    first = results[0]
    return Location(
        name=str(first["name"]),
        country=str(first.get("country", "Unknown")),
        latitude=float(first["latitude"]),
        longitude=float(first["longitude"]),
    ) 
def get_weather(location: Location) -> Weather:
    """Get the current temperature and wind speed for a location."""
    params: dict[str, str | float] = {
        "latitude": location.latitude,
        "longitude": location.longitude,
        "current": "temperature_2m,wind_speed_10m",
    }
    response = requests.get(FORECAST_URL, params=params, timeout=TIMEOUT_SECONDS)
    response.raise_for_status()
    current = response.json()["current"]
    return Weather(
        temperature=float(current["temperature_2m"]),
        wind_speed=float(current["wind_speed_10m"]),
    )


def format_report(location: Location, weather: Weather) -> str:
    """Build the text shown to the user."""
    return (
        f"{location.name}, {location.country}\n"
        f"Temperature: {weather.temperature} °C\n"
        f"Wind: {weather.wind_speed} km/h"
    )  
