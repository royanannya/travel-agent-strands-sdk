# AI Travel Planner ✈️

An AI-powered travel planning agent built with [Strands SDK](https://strandsagents.com/) and [Amazon Bedrock](ttps://aws.amazon.com/bedrock/?trk=be7b5579-904d-4ab5-808c-91e14f22671e&sc_channel=el).

Give it a single sentence like *"Plan a 5-day Thailand trip for 2 people under $3000"* and it returns:

- ✈️ Flight options
- 🏨 Hotel recommendations
- 🌦️ Weather & packing advice
- 📋 Full day-by-day itinerary
- 💰 Budget breakdown

![Streamlit UI](https://img.shields.io/badge/UI-Streamlit-FF4B4B?logo=streamlit&logoColor=white)
![Python](https://img.shields.io/badge/Python-3.9+-3776AB?logo=python&logoColor=white)
![AWS](https://img.shields.io/badge/AWS-Bedrock-FF9900?logo=amazonaws&logoColor=white)

## Architecture

```
User (Streamlit UI / CLI)
         │
         ▼
┌─────────────────────────┐
│      Strands Agent       │
│  (Claude Sonnet 4.5)     │
│     Amazon Bedrock       │
└───────────┬─────────────┘
            │
   ┌────────┼────────┬──────────────┐
   ▼        ▼        ▼              ▼
Flights   Hotels   Weather      Itinerary
 Tool      Tool     Tool         Builder
   │        │        │              │
   ▼        ▼        ▼              ▼
 APIs     APIs     APIs            S3
```

## Stack

| Component | Purpose |
|-----------|---------|
| **Strands SDK** | Agent framework with `@tool` decorators |
| **Amazon Bedrock** | Claude Sonnet 4.5 LLM |
| **Streamlit** | Web UI |
| **AWS Secrets Manager** | Secure API key storage |
| **S3** | Itinerary persistence |
| **CloudWatch** | Logging & observability |

## Quick Start

### 1. Clone the repo

```bash
git clone https://github.com/YOUR_USERNAME/travel-agent-strands-sdk.git
cd travel-agent-strands-sdk
```

### 2. Install dependencies

```bash
pip install -r requirements.txt
```

### 3. Configure AWS

```bash
aws configure
```

Make sure Claude Sonnet 4.5 is enabled in your Amazon Bedrock console (Model access → Enable).

### 4. Run the app

**Streamlit UI (recommended):**

```bash
streamlit run app.py
```

**CLI mode:**

```bash
# Default prompt
python main.py

# Interactive chat
python main.py --interactive

# Custom prompt
python main.py --prompt "Plan a week in Bali for 1 person, budget $2000, love surfing"
```

## Project Structure

```
travel-agent-strands-sdk/
├── app.py                  # Streamlit web UI
├── main.py                 # CLI entry point
├── config.py               # Model, region, system prompt config
├── tools/
│   ├── __init__.py
│   ├── flights.py          # ✈️ Flight search tool
│   ├── hotels.py           # 🏨 Hotel search tool
│   ├── weather.py          # 🌦️ Weather & packing tool
│   └── itinerary.py        # 📋 Itinerary builder (saves to S3)
├── utils/
│   ├── __init__.py
│   ├── secrets.py          # AWS Secrets Manager helper
│   └── logging_handler.py  # CloudWatch-compatible logging
├── requirements.txt
└── README.md
```

## How It Works

1. **You describe your trip** — via the Streamlit sidebar or a text prompt
2. **The agent decides tool order** — reads `@tool` docstrings to understand each function
3. **Tools execute in sequence** — Flights → Hotels → Weather → Itinerary
4. **You get a complete plan** — budget breakdown, packing list, day-by-day schedule

The system prompt enforces tool ordering so budget math stays correct (flights and hotels are priced before the itinerary allocates remaining budget to activities).

## Streamlit UI Features

- **Sidebar controls** — origin, destination, days, travelers, budget slider, month, interests
- **One-click planning** — "Plan My Trip" button builds the prompt for you
- **Chat interface** — ask follow-up questions to refine the plan
- **Session memory** — conversation history persists during the session

## Extending with Real APIs

The tools ship with simulated data so you can run immediately without API keys. Swap in real APIs by updating the `_get_simulated_*` functions:

| Tool | Suggested APIs |
|------|---------------|
| Flights | [Amadeus](https://developers.amadeus.com/), [Skyscanner](https://developers.skyscanner.net/) |
| Hotels | [Booking.com](https://developers.booking.com/), [Hotels.com](https://rapidapi.com/apidojo/api/hotels4) |
| Weather | [OpenWeatherMap](https://openweathermap.org/api), [WeatherAPI](https://www.weatherapi.com/) |

Store API keys in Secrets Manager:

```bash
aws secretsmanager create-secret \
  --name "travel-agent/flight-api-key" \
  --secret-string '{"api_key": "YOUR_KEY"}'
```

## Production Considerations

| Problem | Solution |
|---------|----------|
| Hardcoded keys | AWS Secrets Manager |
| Infinite tool loops | Max tool-call limits |
| No observability | CloudWatch logging |
| Surprise Bedrock bill | `max_tokens` + billing alarms |
| Zero error handling | `try/except` in every tool |
| Unsafe prompts | Bedrock Guardrails |

## Configuration

Edit `config.py` to change:

```python
AWS_REGION = "us-east-1"
MODEL_ID = "us.anthropic.claude-sonnet-4-5-20250929-v1:0"
MODEL_TEMPERATURE = 0.3      # Lower = more deterministic planning
MAX_TOKENS = 4096
S3_BUCKET = "travel-itineraries"
```

## License

MIT
