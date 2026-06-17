import os
import requests
from langchain.tools import tool
from tavily import TavilyClient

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