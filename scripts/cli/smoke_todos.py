from __future__ import annotations

import asyncio

from scripts.cli.common import run_prompt


PROMPTS = [
    "List 3 todos starting from skip 0.",
    "Get todo with id 1.",
    "Get 2 random todos.",
    "Get todos for userId 5.",
    "Create a todo 'Use DummyJSON via service layer' for userId 5 and mark it not completed.",
    "Update todo with id 1 and set completed to false.",
    "Delete todo with id 1.",
]


async def main() -> None:
    for prompt in PROMPTS:
        print(f"\n>>> {prompt}")
        print(await run_prompt(prompt, graph_id="todo_agent"))


if __name__ == "__main__":
    asyncio.run(main())