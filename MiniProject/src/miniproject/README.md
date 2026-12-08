# Weather CLI

A small command-line tool that shows the current weather for any city,
using the free [Open-Meteo](https://open-meteo.com/) API (no API key needed).

## How it works

1. Looks up the city's latitude and longitude with the Open-Meteo geocoding API.
2. Fetches the current temperature and wind speed for those coordinates.
3. Prints a short summary.

## Setup

Requires [uv](https://docs.astral.sh/uv/).

```
uv sync
```

## Usage

```
uv run miniproject Kathmandu
uv run miniproject "New York"
uv run miniproject --help
```

Example output:

```
Kathmandu, Nepal
Temperature: 18.4 °C
Wind: 5.2 km/h
```

If the city doesn't exist, or there's no internet connection, the tool prints a friendly message instead of crashing.

## Checks

```
uv run mypy src
uv run ruff check .
uv run ruff format --check .
```

## What I learned 

- `requests` doesn't ship type information, so mypy needed the `types-requests` stubs.
- `response.json()` returns `Any`, so mypy can't check raw JSON. 