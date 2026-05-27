"""
Streamlit UI for the AI Travel Planner.

Run with:
    streamlit run app.py
"""

import streamlit as st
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


# --- Page Config ---
st.set_page_config(
    page_title="AI Travel Planner ✈️",
    page_icon="✈️",
    layout="centered",
)


# --- Agent Setup (cached so it doesn't reinitialize on every interaction) ---
@st.cache_resource
def get_agent():
    """Create and cache the travel agent."""
    model = BedrockModel(
        model_id=MODEL_ID,
        region_name=AWS_REGION,
        temperature=MODEL_TEMPERATURE,
        max_tokens=MAX_TOKENS,
    )
    return Agent(
        model=model,
        system_prompt=SYSTEM_PROMPT,
        tools=[search_flights, search_hotels, get_weather, build_itinerary],
    )


# --- UI ---
st.title("✈️ AI Travel Planner")
st.caption("Powered by Strands SDK + Amazon Bedrock (Claude 3.5 Sonnet)")

# Sidebar with trip parameters
with st.sidebar:
    st.header("🗺️ Trip Details")

    origin = st.text_input("Flying from", value="New York", placeholder="City or airport code")
    destination = st.text_input("Destination", value="Thailand", placeholder="Where do you want to go?")

    col1, col2 = st.columns(2)
    with col1:
        num_days = st.number_input("Days", min_value=1, max_value=30, value=5)
    with col2:
        num_people = st.number_input("Travelers", min_value=1, max_value=10, value=2)

    budget = st.slider("Total Budget (USD)", min_value=500, max_value=20000, value=3000, step=250)

    travel_month = st.selectbox(
        "Travel Month",
        ["January", "February", "March", "April", "May", "June",
         "July", "August", "September", "October", "November", "December"],
        index=2,
    )

    interests = st.multiselect(
        "Interests",
        ["Beaches", "Food", "Temples", "Nightlife", "Adventure", "Shopping", "Relaxation"],
        default=["Beaches", "Food", "Temples"],
    )

    st.divider()
    # st.markdown("**Or type a custom request below** 👇")

# Build the prompt from sidebar inputs
def build_prompt() -> str:
    interests_str = ", ".join(interests) if interests else "general sightseeing"
    return (
        f"Plan a {num_days}-day trip to {destination} for {num_people} people. "
        f"Flying from {origin}. "
        f"Total budget is ${budget}. "
        f"Traveling in {travel_month}. "
        f"We love: {interests_str}."
    )


# Chat interface
if "messages" not in st.session_state:
    st.session_state.messages = []

# Display chat history
for message in st.session_state.messages:
    with st.chat_message(message["role"]):
        st.markdown(message["content"])

# Plan Trip button + custom input
col_btn, col_spacer = st.columns([1, 2])
with col_btn:
    plan_clicked = st.button("🚀 Plan My Trip", type="primary", use_container_width=True)

user_input = st.chat_input("Or ask anything about travel...")

# Handle input
prompt = None
if plan_clicked:
    prompt = build_prompt()
elif user_input:
    prompt = user_input

if prompt:
    # Show user message
    st.session_state.messages.append({"role": "user", "content": prompt})
    with st.chat_message("user"):
        st.markdown(prompt)

    # Get agent response
    with st.chat_message("assistant"):
        with st.spinner("✈️ Planning your trip..."):
            try:
                agent = get_agent()
                response = agent(prompt)
                response_text = str(response)
            except Exception as e:
                response_text = (
                    f"❌ **Error:** {str(e)}\n\n"
                    "Make sure you have:\n"
                    "1. AWS credentials configured (`aws configure`)\n"
                    "2. Claude 3.5 Sonnet enabled in Amazon Bedrock\n"
                    f"3. Access to region: `{AWS_REGION}`"
                )

        st.markdown(response_text)

    st.session_state.messages.append({"role": "assistant", "content": response_text})
