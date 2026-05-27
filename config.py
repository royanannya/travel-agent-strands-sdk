"""Configuration for the AI Travel Planner."""

# AWS Region
AWS_REGION = "us-east-1"

# Amazon Bedrock Model
MODEL_ID = "us.anthropic.claude-sonnet-4-5-20250929-v1:0"
MODEL_TEMPERATURE = 0.3
MAX_TOKENS = 4096

# S3 Bucket for itineraries (update with your bucket name)
S3_BUCKET = "travel-itineraries"

# Secrets Manager keys
FLIGHT_API_SECRET = "travel-agent/flight-api-key"
HOTEL_API_SECRET = "travel-agent/hotel-api-key"
WEATHER_API_SECRET = "travel-agent/weather-api-key"

# Agent system prompt
SYSTEM_PROMPT = """You are a smart, friendly AI travel planner.

When a user asks you to plan a trip, ALWAYS follow this order:
1. Search flights first — find the best options for the route and dates
2. Search hotels second — match the destination and budget
3. Check weather — so you can advise on packing and activities
4. Build the itinerary last — using all gathered info and remaining budget

Rules:
- Always calculate total costs and compare against the user's budget
- If the budget is tight, suggest cheaper alternatives
- Include packing recommendations based on weather
- Be specific with dates, prices, and recommendations
- Format your final response clearly with sections for flights, hotels, weather, and itinerary
- Add a budget summary at the end showing total spend vs budget

Be conversational and helpful. Add personality to your recommendations.
"""
