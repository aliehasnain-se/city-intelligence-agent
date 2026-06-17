# 🛰️ City Intelligence Agent

A Streamlit chatbot that gives you real-time weather and news for any city, powered by a LangChain agent using Mistral AI.

## Features
- 🌤️ Live weather via OpenWeatherMap
- 📰 Latest news via Tavily Search
- 🤖 LangChain agent with Mistral (open-mistral-7b)

## Setup

````bash
git clone https://github.com/YOUR_USERNAME/city-intelligence-agent
cd city-intelligence-agent
python -m venv .venv
source .venv/bin/activate  # Windows: .venv\Scripts\activate
pip install -r requirements.txt
````

Create a `.env` file:
````
OPENWEATHER_API_KEY=your_key
TAVILY_API_KEY=your_key
MISTRAL_API_KEY=your_key
````

## Run
````bash
streamlit run app.py
````