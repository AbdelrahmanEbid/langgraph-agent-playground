from __future__ import annotations

import os
from typing import Any

from langgraph_sdk import get_client


def _flatten_content(content: Any) -> str:
    if isinstance(content, str):
        return content
    if isinstance(content, list):
        parts: list[str] = []
        for item in content:
            if isinstance(item, str):
                parts.append(item)
            elif isinstance(item, dict):
                text = item.get("text")
                if isinstance(text, str):
                    parts.append(text)
        return "\n".join(part for part in parts if part)
    return str(content)


async def resolve_assistant(
    url: str,
    assistant_id: str | None = None,
    graph_id: str | None = None,
) -> tuple[Any, str]:
    client = get_client(url=url)
    if assistant_id:
        return client, assistant_id

    assistants = await client.assistants.search()
    if not assistants:
        raise RuntimeError("No assistants were found on the local LangGraph server.")

    if graph_id:
        matched = [item for item in assistants if item.get("graph_id") == graph_id or item.get("name") == graph_id]
        if not matched:
            raise RuntimeError(f"No assistant found for graph_id '{graph_id}'.")
        return client, matched[0]["assistant_id"]

    return client, assistants[0]["assistant_id"]


async def run_prompt(
    prompt: str,
    url: str | None = None,
    assistant_id: str | None = None,
    graph_id: str | None = None,
) -> str:
    resolved_url = url or os.getenv("LANGGRAPH_API_URL", "http://localhost:8000")
    client, resolved_assistant_id = await resolve_assistant(
        resolved_url,
        assistant_id=assistant_id,
        graph_id=graph_id,
    )
    thread = await client.threads.create()

    final_text = ""
    last_tool_text = ""
    error_text = ""
    async for chunk in client.runs.stream(
        thread["thread_id"],
        resolved_assistant_id,
        input={"messages": [{"role": "human", "content": prompt}]},
    ):
        if chunk.event == "error":
            message = chunk.data.get("message") or chunk.data.get("error") or "Unknown LangGraph run error"
            error_text = str(message)
            continue
        if chunk.event != "values":
            continue
        messages = chunk.data.get("messages") or []
        if not messages:
            continue
        last_message = messages[-1]
        message_type = last_message.get("type")
        if message_type == "tool":
            last_tool_text = _flatten_content(last_message.get("content"))
            continue
        if message_type != "ai":
            continue
        content = last_message.get("content")
        final_text = _flatten_content(content)

    return final_text or last_tool_text or error_text
