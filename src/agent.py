"""
LangGraph AI Agent with Gemini LLM
"""
from langgraph.prebuilt import create_react_agent
from langchain_google_genai import ChatGoogleGenerativeAI
from langchain_core.tools import tool
import os


@tool
def get_weather(city: str) -> str:
    """Get weather for a given city."""
    return f"It's always sunny in {city}!"


# Initialize the LLM 
llm = ChatGoogleGenerativeAI(
    model="gemini-2.5-flash-lite",
    temperature=0.7,
    api_key=os.getenv("GOOGLE_API_KEY", "AIzaSyA2AZTgqhaNZKX1x51eD59RrltadYonwOY"),
)

# Create the agent graph with tools (simple version without system prompt)
# The LLM will naturally understand to use tools when appropriate
graph = create_react_agent(
    model=llm,
    tools=[get_weather],
)



