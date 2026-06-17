import os
import requests
from dotenv import load_dotenv

load_dotenv()  # must run before TavilyClient() below, which reads TAVILY_API_KEY immediately

import streamlit as st
from langchain.tools import tool
from langchain_mistralai import ChatMistralAI
from langchain.agents import create_agent
from tavily import TavilyClient

# ---------- Tools ----------

@tool
def get_weather(city: str) -> str:
    """Get current weather of a city"""
    API_KEY = os.getenv("OPENWEATHER_API_KEY")
    url = (
        f"https://api.openweathermap.org/data/2.5/weather"
        f"?q={city}&appid={API_KEY}&units=metric"
    )
    response = requests.get(url)
    data = response.json()

    if response.status_code != 200:
        return "Could not fetch weather information."

    temperature = data["main"]["temp"]
    description = data["weather"][0]["description"]

    return f"Weather in {city}: {description}, Temperature: {temperature}°C"


tavily_client = TavilyClient(api_key=os.getenv("TAVILY_API_KEY"))

@tool
def get_news(city: str) -> str:
    """Returns the latest news of a city"""
    response = tavily_client.search(
        query=f"latest news in {city}",
        search_depth="basic",
        max_results=3
    )

    if not response.get("results"):
        return f"No news found for {city}."

    news = []
    for item in response["results"]:
        news.append(
            f"Title: {item.get('title', 'N/A')}\n"
            f"Content: {item.get('content', 'N/A')}\n"
            f"URL: {item.get('url', 'N/A')}\n"
        )

    return "\n".join(news)


# ---------- Agent ----------

llm = ChatMistralAI(model_name="open-mistral-7b")

agent = create_agent(
    model=llm,
    tools=[get_weather, get_news],
    system_prompt="You are a helpful city assistant.",
)


def run_city_agent(user_input: str) -> str:
    result = agent.invoke({"messages": [{"role": "user", "content": user_input}]})
    return result["messages"][-1].content


# ---------- UI ----------

st.set_page_config(
    page_title="City Intelligence Agent",
    page_icon="🛰️",
    layout="centered",
)

st.markdown(
    """
    <div style="display:flex; align-items:baseline; gap:14px; margin-bottom:0.2rem;">
        <span style="font-family:'Courier New', monospace; font-size:1.8rem;
                     font-weight:700; letter-spacing:0.5px;">
            CITY INTELLIGENCE AGENT
        </span>
        <span style="font-family:'Courier New', monospace; font-size:0.7rem;
                     color:#E8A33D; border:1px solid #E8A33D; padding:2px 8px;
                     letter-spacing:1px; border-radius:2px;">
            STATUS: ACTIVE
        </span>
    </div>
    """,
    unsafe_allow_html=True,
)
st.caption("Field briefings on weather and current events for any city, gathered on request.")

with st.sidebar:
    st.markdown(
        "<span style='font-family:Courier New, monospace; letter-spacing:1px; "
        "color:#E8A33D; font-size:0.8rem;'>SOURCES ONLINE</span>",
        unsafe_allow_html=True,
    )
    st.write("🌤️  Weather — OpenWeatherMap")
    st.write("📰  News — Tavily Search")
    st.divider()
    st.caption("Model: Mistral (open-mistral-7b)")
    st.divider()
    if st.button("Clear conversation", use_container_width=True):
        st.session_state.messages = []
        st.rerun()

if "messages" not in st.session_state:
    st.session_state.messages = []

if not st.session_state.messages:
    st.caption("No briefing requested yet. Try one of these:")
    cols = st.columns(3)
    suggestions = ["Weather in Lahore", "News in Karachi", "Weather in Tokyo"]
    for col, suggestion in zip(cols, suggestions):
        if col.button(suggestion, use_container_width=True):
            st.session_state.pending_query = suggestion

for message in st.session_state.messages:
    with st.chat_message(message["role"]):
        st.markdown(message["content"])

query = st.chat_input("Request a briefing — e.g. 'weather in Lahore' or 'news in Karachi'")
if "pending_query" in st.session_state:
    query = st.session_state.pop("pending_query")

if query:
    st.session_state.messages.append({"role": "user", "content": query})
    with st.chat_message("user"):
        st.markdown(query)

    with st.chat_message("assistant"):
        with st.spinner("Gathering intel..."):
            try:
                reply = run_city_agent(query)
            except Exception as e:
                reply = f"Couldn't complete the briefing: {e}"
        st.markdown(reply)

    st.session_state.messages.append({"role": "assistant", "content": reply})