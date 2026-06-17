from dotenv import load_dotenv
load_dotenv()
from langchain_mistralai import ChatMistralAI
from langchain.agents import create_agent
from tools import get_weather, get_news


llm = ChatMistralAI(model_name="open-mistral-7b")

agent = create_agent(
        model=llm,
        tools=[get_weather, get_news],
        system_prompt="You are a helpful city assistant.",
    )

def run_city_agent(user_input: str) -> str:
    result = agent.invoke({"messages": [{"role": "user", "content": user_input}]})
    return result["messages"][-1].content