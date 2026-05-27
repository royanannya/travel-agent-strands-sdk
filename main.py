"""
AI Travel Planner — Built with Strands SDK + Amazon Bedrock

One agent. Four tools. One prompt.
Give it a sentence like "Plan a 5-day Thailand trip for 2 people under $3000"
and get back flights, hotels, weather, itinerary, and budget breakdown.

Usage:
    python main.py                     # Run with default prompt
    python main.py --interactive       # Interactive chat mode
    python main.py --prompt "..."      # Custom one-shot prompt
"""

import argparse
import sys
import logging

from strands import Agent
from strands.models.bedrock import BedrockModel

from config import (
    AWS_REGION,
    MODEL_ID,
    MODEL_TEMPERATURE,
    MAX_TOKENS,
    SYSTEM_PROMPT,
)
from tools import search_flights, search_hotels, get_weather, build_itinerary
from utils.logging_handler import TravelAgentLoggingHandler

# Set up logging
logger = logging.getLogger("travel-agent")


def create_travel_agent() -> Agent:
    """
    Create and configure the AI travel planning agent.

    Returns:
        A configured Strands Agent with all travel tools loaded.
    """
    # Initialize the Bedrock model (Claude 3.5 Sonnet)
    model = BedrockModel(
        model_id=MODEL_ID,
        region_name=AWS_REGION,
        temperature=MODEL_TEMPERATURE,
        max_tokens=MAX_TOKENS,
    )

    # Assemble the agent with tools
    travel_agent = Agent(
        model=model,
        system_prompt=SYSTEM_PROMPT,
        tools=[
            search_flights,
            search_hotels,
            get_weather,
            build_itinerary,
        ],
    )

    logger.info("Travel agent initialized successfully")
    return travel_agent


def run_single_query(agent: Agent, prompt: str) -> None:
    """Run a single query against the travel agent."""
    print("\n" + "━" * 50)
    print("🌍 AI TRAVEL PLANNER")
    print("━" * 50)
    print(f"\n📝 Your request: {prompt}\n")
    print("⏳ Planning your trip...\n")

    response = agent(prompt)

    print("\n" + "━" * 50)
    print("✅ TRIP PLAN COMPLETE")
    print("━" * 50)
    print(f"\n{response}")


def run_interactive(agent: Agent) -> None:
    """Run the agent in interactive chat mode."""
    print("\n" + "━" * 50)
    print("🌍 AI TRAVEL PLANNER — Interactive Mode")
    print("━" * 50)
    print("\nAsk me to plan any trip! Examples:")
    print('  • "Plan a 5-day Thailand trip for 2 people under $3000"')
    print('  • "Find flights from NYC to Tokyo in March"')
    print('  • "What\'s the weather like in Bali in December?"')
    print('\nType "quit" or "exit" to stop.\n')

    while True:
        try:
            user_input = input("You: ").strip()

            if not user_input:
                continue

            if user_input.lower() in ("quit", "exit", "q"):
                print("\n✈️  Happy travels! Goodbye.\n")
                break

            print("\n⏳ Working on it...\n")
            response = agent(user_input)
            print(f"\n🤖 Agent:\n{response}\n")

        except KeyboardInterrupt:
            print("\n\n✈️  Happy travels! Goodbye.\n")
            break
        except Exception as e:
            logger.error(f"Error: {e}")
            print(f"\n❌ Something went wrong: {e}")
            print("Please try again.\n")


def main():
    """Main entry point."""
    parser = argparse.ArgumentParser(
        description="AI Travel Planner — Powered by Strands SDK + Amazon Bedrock"
    )
    parser.add_argument(
        "--interactive", "-i",
        action="store_true",
        help="Run in interactive chat mode",
    )
    parser.add_argument(
        "--prompt", "-p",
        type=str,
        default=None,
        help="Custom prompt for one-shot mode",
    )
    args = parser.parse_args()

    # Create the agent
    try:
        agent = create_travel_agent()
    except Exception as e:
        print(f"\n❌ Failed to initialize agent: {e}")
        print("\nMake sure you have:")
        print("  1. AWS credentials configured (aws configure)")
        print("  2. Claude 3.5 Sonnet enabled in Amazon Bedrock")
        print(f"  3. Access to region: {AWS_REGION}")
        sys.exit(1)

    if args.interactive:
        run_interactive(agent)
    else:
        # Default prompt or custom
        prompt = args.prompt or (
            "Plan a 5-day Thailand trip for 2 people. "
            "Budget is $3000 total. "
            "We love beaches, street food, and temples. "
            "Flying from New York. Traveling in March."
        )
        run_single_query(agent, prompt)


if __name__ == "__main__":
    main()
