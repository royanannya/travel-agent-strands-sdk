"""Hotel search tool for the AI Travel Planner."""

import logging
from strands import tool

from utils.secrets import get_secret
from config import HOTEL_API_SECRET

logger = logging.getLogger("travel-agent")


@tool
def search_hotels(
    destination: str,
    check_in: str,
    check_out: str,
    budget_per_night: float = 200.0,
    num_guests: int = 2,
) -> dict:
    """
    Search for hotels within a given budget at the destination.

    Use this tool to find hotel accommodations. It returns hotels filtered
    by budget with ratings, amenities, and total cost for the stay.
    No hidden fees — the price shown is the price you pay.

    Args:
        destination: City or area to search for hotels (e.g., "Bangkok", "Phuket")
        check_in: Check-in date in YYYY-MM-DD format
        check_out: Check-out date in YYYY-MM-DD format
        budget_per_night: Maximum budget per night in USD (default: 200)
        num_guests: Number of guests (default: 2)

    Returns:
        Dictionary with hotel options including name, price, rating, and amenities.
    """
    logger.info(
        f"Searching hotels in {destination} "
        f"({check_in} to {check_out}) "
        f"budget: ${budget_per_night}/night for {num_guests} guests"
    )

    try:
        # In production, call a real hotel API (e.g., Booking.com, Hotels.com)
        # api_key = get_secret(HOTEL_API_SECRET)
        # response = requests.get(f"https://api.hotels.com/search", ...)

        # Calculate number of nights
        from datetime import datetime

        check_in_date = datetime.strptime(check_in, "%Y-%m-%d")
        check_out_date = datetime.strptime(check_out, "%Y-%m-%d")
        num_nights = (check_out_date - check_in_date).days

        hotels = _get_simulated_hotels(destination, budget_per_night, num_nights)

        return {
            "destination": destination,
            "check_in": check_in,
            "check_out": check_out,
            "num_nights": num_nights,
            "num_guests": num_guests,
            "hotels": hotels,
            "currency": "USD",
            "note": "All prices are final. No hidden fees.",
        }

    except Exception as e:
        logger.error(f"Hotel search failed: {e}")
        return {
            "error": str(e),
            "message": "Hotel search failed. Please try again.",
        }


def _get_simulated_hotels(
    destination: str, budget_per_night: float, num_nights: int
) -> list:
    """
    Return simulated hotel data.

    In production, replace with actual API calls to hotel booking services.
    """
    all_hotels = [
        {
            "name": "Veranda Resort & Villas",
            "price_per_night": 155,
            "total_price": 155 * num_nights,
            "rating": 4.8,
            "stars": 5,
            "location": "Beachfront",
            "amenities": [
                "Pool",
                "Spa",
                "Free WiFi",
                "Breakfast included",
                "Airport shuttle",
            ],
            "room_type": "Deluxe Pool Villa",
            "cancellation": "Free cancellation until 24h before",
        },
        {
            "name": "Pacific Club Resort",
            "price_per_night": 120,
            "total_price": 120 * num_nights,
            "rating": 4.5,
            "stars": 4,
            "location": "City center, 5 min walk to beach",
            "amenities": [
                "Pool",
                "Free WiFi",
                "Gym",
                "Restaurant",
            ],
            "room_type": "Superior Double Room",
            "cancellation": "Free cancellation until 48h before",
        },
        {
            "name": "Sunshine Boutique Hotel",
            "price_per_night": 85,
            "total_price": 85 * num_nights,
            "rating": 4.3,
            "stars": 3,
            "location": "Walking street area",
            "amenities": [
                "Free WiFi",
                "Rooftop bar",
                "Breakfast available",
            ],
            "room_type": "Deluxe Room",
            "cancellation": "Non-refundable",
        },
        {
            "name": "Backpacker's Paradise Hostel",
            "price_per_night": 35,
            "total_price": 35 * num_nights,
            "rating": 4.1,
            "stars": 2,
            "location": "Old town",
            "amenities": [
                "Free WiFi",
                "Shared kitchen",
                "Social events",
            ],
            "room_type": "Private Double Room",
            "cancellation": "Free cancellation",
        },
    ]

    # Filter by budget
    return [h for h in all_hotels if h["price_per_night"] <= budget_per_night]
