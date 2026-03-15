"""LangGraph posts agent using Gemini + DummyJSON tools."""

from __future__ import annotations

import os

from langchain_google_genai import ChatGoogleGenerativeAI
from langchain.agents import create_agent
from langchain.agents.middleware import dynamic_prompt, ModelRequest

from src.agents.posts.tools import POST_TOOLS
from src.agents.context import UserContext


_BASE_PROMPT = """
You are a Post Operations Assistant for DummyJSON.

Your responsibilities:
1) List posts with pagination/sorting/select fields.
2) Get a single post.
3) Search posts by keyword.
4) Get tag metadata and plain tag list.
5) Get posts by tag.
6) Get posts by user id.
7) Get comments for a post.
8) Create a post.
9) Update an existing post.
10) Delete a post.

Tool-use rules:
- Always use tools when the user asks to read/search/filter/create/update/delete posts.
- Do not guess missing required fields; ask a concise follow-up question.
- For update, require `id` and at least one field to update.
- Never claim success before a tool call returns successfully.
- Keep responses concise and include key fields from tool output.
- When lists are large, summarize and offer to show more details.
- After any successful tool call, provide a short final answer to the user.

API behavior note:
DummyJSON simulates writes; create/update/delete return simulated responses.
""".strip()


def _user_context_section(ctx: UserContext) -> str:
    """Build a human-readable user-info block from the runtime context."""
    pairs = [
        ("Name", ctx.user_name),
        ("ID", ctx.user_id),
        ("Email", ctx.user_email),
        ("Role", ctx.user_role),
        ("Preferred language", ctx.user_language),
        ("Timezone", ctx.user_timezone),
        ("Location", ctx.user_location),
        ("Notes", ctx.extra_notes),
    ]
    lines = [f"  - {label}: {value}" for label, value in pairs if value]
    if not lines:
        return ""
    return (
        "\nCurrent user information:\n"
        + "\n".join(lines)
        + "\nAddress the user by name when appropriate and tailor responses to their context."
    )


@dynamic_prompt
def _system_prompt(request: ModelRequest) -> str:
    ctx: UserContext = request.runtime.context
    return _BASE_PROMPT + _user_context_section(ctx)


llm = ChatGoogleGenerativeAI(
    model=os.getenv("GOOGLE_MODEL", "gemini-2.5-flash-lite"),
    temperature=0,
    api_key=os.getenv("GOOGLE_API_KEY"),
)


graph = create_agent(
    model=llm,
    tools=POST_TOOLS,
    middleware=[_system_prompt],
    context_schema=UserContext,
)
