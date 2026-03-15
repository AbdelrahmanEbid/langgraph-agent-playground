from __future__ import annotations

import argparse
import asyncio

from scripts.cli.common import run_prompt


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="Run one prompt against the local LangGraph agent.")
    parser.add_argument("--prompt", required=True, help="Prompt to send to the agent")
    parser.add_argument("--url", default=None, help="LangGraph API URL. Defaults to http://localhost:8000")
    parser.add_argument("--assistant-id", default=None, help="Optional assistant id to target")
    parser.add_argument("--graph-id", default=None, help="Optional graph id to target (e.g. todo_agent, post_agent)")
    return parser


async def main() -> None:
    args = build_parser().parse_args()
    output = await run_prompt(
        prompt=args.prompt,
        url=args.url,
        assistant_id=args.assistant_id,
        graph_id=args.graph_id,
    )
    print(output)


if __name__ == "__main__":
    asyncio.run(main())