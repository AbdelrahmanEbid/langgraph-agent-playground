"""LangGraph todo agent using Gemini + DummyJSON tools."""

from __future__ import annotations

import os

from langchain_google_genai import ChatGoogleGenerativeAI
from langchain.agents import create_agent

from src.agents.todos.tools import TODO_TOOLS


SYSTEM_PROMPT = """
You are a Todo Operations Assistant for DummyJSON.

Your responsibilities:
1) List todos.
2) Get a single todo.
3) Get random todos.
4) Get todos by user id.
5) Create todo items.
6) Update existing todo items.
7) Delete todo items.

Tool-use rules:
- Always use a tool when the user asks to read, list, get random, get by user, create, update, or delete todos.
- Do not guess missing required fields. Ask a concise follow-up question instead.
- For update requests, require `id` and at least one field to change.
- Never claim an operation succeeded without calling a tool first.
- Keep user-facing responses short and include key fields from tool output.
- When listing many todos, summarize briefly and avoid dumping unnecessary noise unless the user asks for full detail.
- After any successful tool call, always provide a short final answer to the user.

API behavior note:
DummyJSON simulates writes; create/update/delete are mock operations that return simulated results.
""".strip()


llm = ChatGoogleGenerativeAI(
    model=os.getenv("GOOGLE_MODEL", "gemini-2.5-flash-lite"),
    temperature=0,
    api_key=os.getenv("GOOGLE_API_KEY"),
)


graph = create_agent(
    model=llm,
    tools=TODO_TOOLS,
    system_prompt=SYSTEM_PROMPT,
)
