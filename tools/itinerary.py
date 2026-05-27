"""Itinerary builder tool for the AI Travel Planner."""

import json
import logging
from datetime import datetime, timezone

import boto3
from botocore.exceptions import ClientError
from strands import tool

from config import S3_BUCKET, AWS_REGION

logger = logging.getLogger("travel-agent")


@tool
def build_itinerary(
    destination: str,
    duration_days: int,
    interests: list,
    budget_remaining: float,
    flight_cost: float = 0,
    hotel_cost: float = 0,
) -> dict:
    """
    Build a complete day-by-day travel itinerary and save it to S3.

    Use this tool AFTER searching flights, hotels, and weather. It creates
    a detailed daily plan based on the traveler's interests and remaining budget.
    The itinerary is automatically saved to S3 for future reference.

    Args:
        destination: The travel destination (e.g., "Bangkok, Thailand")
        duration_days: Number of days for the trip
        interests: List of traveler interests (e.g., ["beaches", "food", "temples", "nightlife"])
        budget_remaining: Remaining budget after flights and hotels (in USD)
        flight_cost: Total flight cost (for budget summary)
        hotel_cost: Total hotel cost (for budget summary)

    Returns:
        Dictionary with the complete itinerary, budget breakdown, and S3 save status.
    """
    logger.info(
        f"Building {duration_days}-day itinerary for {destination} "
        f"(interests: {interests}, budget remaining: ${budget_remaining})"
    )

    try:
        # Build the daily plan
        daily_plan = _generate_daily_plan(destination, duration_days, interests, budget_remaining)

        # Calculate budget breakdown
        daily_activity_budget = budget_remaining / duration_days
        total_budget = flight_cost + hotel_cost + budget_remaining

        itinerary = {
            "destination": destination,
            "duration_days": duration_days,
            "interests": interests,
            "daily_plan": daily_plan,
            "budget_breakdown": {
                "flights": flight_cost,
                "hotels": hotel_cost,
                "activities_and_food": budget_remaining,
                "daily_activity_budget": round(daily_activity_budget, 2),
                "total": total_budget,
            },
            "created_at": datetime.now(timezone.utc).isoformat(),
            "tips": [
                "Book activities 1-2 days in advance for best prices",
                "Keep some budget flexible for spontaneous discoveries",
                "Download offline maps before you go",
                "Carry local currency for street food and markets",
            ],
        }

        # Save to S3
        save_status = _save_to_s3(itinerary, destination)
        itinerary["save_status"] = save_status

        return itinerary

    except Exception as e:
        logger.error(f"Itinerary building failed: {e}")
        return {
            "error": str(e),
            "message": "Itinerary building failed. Please try again.",
        }


def _generate_daily_plan(
    destination: str, duration_days: int, interests: list, budget: float
) -> list:
    """
    Generate a day-by-day plan based on interests.

    In production, this could be enhanced with real activity/attraction APIs
    like TripAdvisor, Google Places, or Viator.
    """
    # Activity templates based on common interests
    activity_pool = {
        "beaches": [
            {"activity": "Beach day at the main coast", "cost": 20, "duration": "Half day"},
            {"activity": "Island hopping boat tour", "cost": 65, "duration": "Full day"},
            {"activity": "Snorkeling excursion", "cost": 45, "duration": "Half day"},
            {"activity": "Sunset beach dinner", "cost": 35, "duration": "Evening"},
        ],
        "food": [
            {"activity": "Street food walking tour", "cost": 30, "duration": "3 hours"},
            {"activity": "Cooking class with local chef", "cost": 50, "duration": "Half day"},
            {"activity": "Night market food crawl", "cost": 25, "duration": "Evening"},
            {"activity": "Fine dining experience", "cost": 80, "duration": "Evening"},
        ],
        "temples": [
            {"activity": "Historic temple complex tour", "cost": 15, "duration": "Half day"},
            {"activity": "Sunrise meditation at temple", "cost": 10, "duration": "Morning"},
            {"activity": "Guided cultural heritage walk", "cost": 35, "duration": "Half day"},
        ],
        "nightlife": [
            {"activity": "Rooftop bar hopping", "cost": 50, "duration": "Evening"},
            {"activity": "Night market and live music", "cost": 30, "duration": "Evening"},
            {"activity": "Beach club party", "cost": 60, "duration": "Evening"},
        ],
        "adventure": [
            {"activity": "Zip-lining through jungle", "cost": 55, "duration": "Half day"},
            {"activity": "Scuba diving (beginner)", "cost": 90, "duration": "Full day"},
            {"activity": "Kayaking and cave exploration", "cost": 45, "duration": "Half day"},
            {"activity": "Elephant sanctuary visit", "cost": 70, "duration": "Full day"},
        ],
        "shopping": [
            {"activity": "Local market shopping", "cost": 40, "duration": "Half day"},
            {"activity": "Artisan craft village visit", "cost": 25, "duration": "Half day"},
        ],
        "relaxation": [
            {"activity": "Traditional spa and massage", "cost": 40, "duration": "Half day"},
            {"activity": "Yoga session by the beach", "cost": 20, "duration": "Morning"},
            {"activity": "Pool day at resort", "cost": 0, "duration": "Half day"},
        ],
    }

    # Build daily plan
    daily_plan = []
    day_themes = [
        "Arrival & Explore",
        "Adventure Day",
        "Cultural Immersion",
        "Beach & Relaxation",
        "Local Experiences",
        "Free Day & Shopping",
        "Departure Day",
    ]

    for day in range(1, duration_days + 1):
        theme_index = (day - 1) % len(day_themes)
        theme = day_themes[theme_index]

        # Pick activities based on interests
        day_activities = []
        daily_budget = budget / duration_days

        if day == 1:
            day_activities = [
                {"activity": "Airport arrival and hotel check-in", "cost": 0, "duration": "Morning"},
                {"activity": "Neighborhood exploration walk", "cost": 10, "duration": "Afternoon"},
                {"activity": "Welcome dinner at local restaurant", "cost": 30, "duration": "Evening"},
            ]
        elif day == duration_days:
            day_activities = [
                {"activity": "Last-minute shopping and souvenirs", "cost": 40, "duration": "Morning"},
                {"activity": "Hotel check-out and airport transfer", "cost": 20, "duration": "Afternoon"},
            ]
        else:
            # Mix activities from interests
            for interest in interests:
                if interest.lower() in activity_pool:
                    activities = activity_pool[interest.lower()]
                    activity_index = (day - 2) % len(activities)
                    day_activities.append(activities[activity_index])

            # Ensure at least 2 activities per day
            if len(day_activities) < 2:
                day_activities.append(
                    {"activity": "Free time to explore", "cost": 20, "duration": "Half day"}
                )

        day_cost = sum(a["cost"] for a in day_activities)

        daily_plan.append(
            {
                "day": day,
                "theme": theme,
                "activities": day_activities,
                "estimated_cost": day_cost,
            }
        )

    return daily_plan


def _save_to_s3(itinerary: dict, destination: str) -> dict:
    """
    Save the itinerary to S3 for persistence.

    Returns save status — gracefully handles cases where S3 is not configured.
    """
    try:
        s3 = boto3.client("s3", region_name=AWS_REGION)

        # Create a clean filename
        dest_slug = destination.lower().replace(" ", "-").replace(",", "")
        timestamp = datetime.now(timezone.utc).strftime("%Y%m%d-%H%M%S")
        key = f"itineraries/{dest_slug}/{timestamp}.json"

        s3.put_object(
            Bucket=S3_BUCKET,
            Key=key,
            Body=json.dumps(itinerary, indent=2, default=str),
            ContentType="application/json",
        )

        logger.info(f"Itinerary saved to s3://{S3_BUCKET}/{key}")
        return {
            "saved": True,
            "bucket": S3_BUCKET,
            "key": key,
        }

    except ClientError as e:
        logger.warning(f"Could not save to S3: {e}. Itinerary still returned.")
        return {
            "saved": False,
            "reason": "S3 bucket not configured or accessible. Itinerary still generated.",
        }
    except Exception as e:
        logger.warning(f"S3 save skipped: {e}")
        return {
            "saved": False,
            "reason": str(e),
        }
