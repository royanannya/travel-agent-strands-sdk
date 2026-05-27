"""Weather check tool for the AI Travel Planner."""

import logging
from strands import tool

from utils.secrets import get_secret
from config import WEATHER_API_SECRET

logger = logging.getLogger("travel-agent")


@tool
def get_weather(
    destination: str,
    travel_month: str,
) -> dict:
    """
    Get weather forecast and packing recommendations for a destination.

    Use this tool to check expected weather conditions at the travel destination.
    It provides average temperature, weather conditions, rainfall info,
    and specific packing recommendations so travelers are prepared.

    Args:
        destination: The travel destination city or region (e.g., "Bangkok", "Phuket")
        travel_month: The month of travel (e.g., "March", "December")

    Returns:
        Dictionary with temperature, conditions, humidity, rainfall,
        and packing must-haves.
    """
    logger.info(f"Checking weather for {destination} in {travel_month}")

    try:
        # In production, call a real weather API (e.g., OpenWeatherMap, WeatherAPI)
        # api_key = get_secret(WEATHER_API_SECRET)
        # response = requests.get(f"https://api.weather.com/forecast", ...)

        weather_data = _get_simulated_weather(destination, travel_month)
        return weather_data

    except Exception as e:
        logger.error(f"Weather check failed: {e}")
        return {
            "error": str(e),
            "message": "Weather check failed. Please try again.",
        }


def _get_simulated_weather(destination: str, travel_month: str) -> dict:
    """
    Return simulated weather data based on destination and month.

    In production, replace with actual weather API calls.
    """
    # Simplified weather data for common destinations
    # In reality, you'd call OpenWeatherMap or similar
    weather_profiles = {
        "hot_dry": {
            "avg_temp_celsius": 32,
            "avg_temp_fahrenheit": 90,
            "conditions": "Hot and dry with clear skies",
            "humidity": "40%",
            "rainfall": "Minimal (< 20mm)",
            "uv_index": "Very High (9-11)",
            "packing_must_haves": [
                "Light cotton clothing",
                "Sunscreen SPF 50+",
                "Wide-brim hat",
                "Sunglasses",
                "Reusable water bottle",
                "Light sandals",
            ],
            "warnings": [],
        },
        "hot_humid": {
            "avg_temp_celsius": 30,
            "avg_temp_fahrenheit": 86,
            "conditions": "Hot and humid with occasional showers",
            "humidity": "75-85%",
            "rainfall": "Moderate (80-150mm)",
            "uv_index": "High (7-9)",
            "packing_must_haves": [
                "Light breathable clothing",
                "Compact umbrella",
                "Waterproof phone pouch",
                "Sunscreen SPF 50+",
                "Insect repellent",
                "Quick-dry towel",
                "Flip flops / water sandals",
            ],
            "warnings": ["Brief afternoon rain showers are common"],
        },
        "mild": {
            "avg_temp_celsius": 26,
            "avg_temp_fahrenheit": 79,
            "conditions": "Mild with pleasant temperatures",
            "humidity": "55-65%",
            "rainfall": "Low (30-50mm)",
            "uv_index": "Moderate (5-7)",
            "packing_must_haves": [
                "Light colored t-shirts",
                "Beach flip flops",
                "Compact umbrella",
                "Sunscreen SPF 30+",
                "Light jacket for evenings",
                "Comfortable walking shoes",
            ],
            "warnings": [],
        },
        "rainy": {
            "avg_temp_celsius": 28,
            "avg_temp_fahrenheit": 82,
            "conditions": "Rainy season — frequent heavy showers",
            "humidity": "85-95%",
            "rainfall": "Heavy (200-350mm)",
            "uv_index": "Moderate (4-6)",
            "packing_must_haves": [
                "Waterproof jacket",
                "Waterproof bag/backpack cover",
                "Quick-dry clothing",
                "Waterproof sandals",
                "Compact umbrella",
                "Ziplock bags for electronics",
                "Insect repellent",
            ],
            "warnings": [
                "Expect daily rain, usually in afternoons",
                "Some islands may have limited ferry service",
                "Flash flooding possible in low areas",
            ],
        },
    }

    # Simple month-based weather selection for tropical destinations
    rainy_months = ["june", "july", "august", "september", "october"]
    hot_months = ["march", "april", "may"]
    mild_months = ["november", "december", "january", "february"]

    month_lower = travel_month.lower()

    if month_lower in rainy_months:
        profile = weather_profiles["rainy"]
    elif month_lower in hot_months:
        profile = weather_profiles["hot_dry"]
    elif month_lower in mild_months:
        profile = weather_profiles["mild"]
    else:
        profile = weather_profiles["hot_humid"]

    return {
        "destination": destination,
        "month": travel_month,
        **profile,
    }
