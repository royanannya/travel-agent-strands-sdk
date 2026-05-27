"""Flight search tool for the AI Travel Planner."""

import logging
from strands import tool

from utils.secrets import get_secret
from config import FLIGHT_API_SECRET

logger = logging.getLogger("travel-agent")


@tool
def search_flights(
    origin: str,
    destination: str,
    departure_date: str,
    return_date: str,
    num_passengers: int = 1,
) -> dict:
    """
    Search for available flights between two cities.

    Use this tool to find flight options for a trip. It returns a list of
    available flights with airline names, prices per person, number of stops,
    flight duration, and departure times.

    Args:
        origin: Departure city or airport code (e.g., "New York" or "JFK")
        destination: Arrival city or airport code (e.g., "Bangkok" or "BKK")
        departure_date: Departure date in YYYY-MM-DD format
        return_date: Return date in YYYY-MM-DD format
        num_passengers: Number of passengers (default: 1)

    Returns:
        Dictionary with flight options including airline, price, stops, and duration.
    """
    logger.info(
        f"Searching flights: {origin} → {destination} "
        f"({departure_date} to {return_date}) for {num_passengers} passenger(s)"
    )

    try:
        # In production, this would call a real flight API (e.g., Amadeus, Skyscanner)
        # api_key = get_secret(FLIGHT_API_SECRET)
        # response = requests.get(f"https://api.flights.com/search", ...)

        # Simulated flight data for demonstration
        flights = _get_simulated_flights(origin, destination, num_passengers)

        return {
            "origin": origin,
            "destination": destination,
            "departure_date": departure_date,
            "return_date": return_date,
            "num_passengers": num_passengers,
            "flights": flights,
            "currency": "USD",
        }

    except Exception as e:
        logger.error(f"Flight search failed: {e}")
        return {
            "error": str(e),
            "message": "Flight search failed. Please try again.",
        }


def _get_simulated_flights(origin: str, destination: str, num_passengers: int) -> list:
    """
    Return simulated flight data.

    In production, replace this with actual API calls to flight search services
    like Amadeus, Skyscanner, or Google Flights API.
    """
    # Base prices vary by route complexity
    base_prices = {
        "direct": 510,
        "one_stop": 440,
        "two_stops": 350,
    }

    return [
        {
            "airline": "Thai Airways",
            "flight_number": "TG316",
            "price_per_person": base_prices["direct"],
            "total_price": base_prices["direct"] * num_passengers,
            "stops": 0,
            "duration": "6h 30m",
            "departure_time": "08:30",
            "arrival_time": "15:00",
            "class": "Economy",
            "baggage": "30kg included",
            "note": "Direct flight. Premium service.",
        },
        {
            "airline": "IndiGo",
            "flight_number": "6E1234",
            "price_per_person": base_prices["one_stop"],
            "total_price": base_prices["one_stop"] * num_passengers,
            "stops": 1,
            "duration": "9h 15m",
            "departure_time": "11:45",
            "arrival_time": "21:00",
            "class": "Economy",
            "baggage": "20kg included",
            "layover": "2h in Delhi",
            "note": "One stop. Budget-friendly option.",
        },
        {
            "airline": "AirAsia",
            "flight_number": "AK702",
            "price_per_person": base_prices["two_stops"],
            "total_price": base_prices["two_stops"] * num_passengers,
            "stops": 2,
            "duration": "14h 00m",
            "departure_time": "23:55",
            "arrival_time": "13:55+1",
            "class": "Economy",
            "baggage": "20kg (add-on)",
            "layover": "3h in KL, 2h in Singapore",
            "note": "Cheapest option. Red-eye flight.",
        },
    ]
