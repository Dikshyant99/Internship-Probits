"""Command-line entry point: `uv run miniproject <city>`."""

import argparse

import requests

from miniproject.weather import (
    CityNotFoundError,
    format_report,
    get_location,
    get_weather,
)


def main() -> None:
    parser = argparse.ArgumentParser(description="Show the current weather for a city.")
    parser.add_argument("city", help="name of the city, e.g. Kathmandu")
    args = parser.parse_args()
    city: str = args.city

    try:
        location = get_location(city)
        weather = get_weather(location)
    except CityNotFoundError as error:
        print(error)
        raise SystemExit(1) from None
    except requests.RequestException:
        print("Couldn't reach the weather service. Check your internet connection.")
        raise SystemExit(1) from None

    print(format_report(location, weather))