from __future__ import annotations

import asyncio

from scripts.cli.common import run_prompt


PROMPTS = [
    "List 5 posts sorted by title ascending and return only title,userId,reactions.",
    "Get post with id 1.",
    "Search posts for the keyword love with limit 5.",
    "Get all posts tags metadata.",
    "Get posts tag list.",
    "Get posts by tag life.",
    "Get posts by userId 5.",
    "Get comments for post id 1.",
    "Create a post with title 'Learning LangGraph with posts agent', body 'This is a simulated post', userId 5, and tags ['learning','langgraph'].",
    "Update post id 1 title to 'I think I should shift to the moon'.",
    "Delete post with id 1.",
]


async def main() -> None:
    for prompt in PROMPTS:
        print(f"\n>>> {prompt}")
        print(await run_prompt(prompt, graph_id="post_agent"))


if __name__ == "__main__":
    asyncio.run(main())
