import asyncio
from langgraph_sdk import get_client

async def main():
    client = get_client(
        url= "http://localhost:8000",
    )

    assistants = await client.assistants.search()
    agent = assistants[0]

    thread = await client.threads.create()

    input_data = {
        "messages": [
            {"role": "human", "content": "what's the weather in la"}
        ]
    }

    async for chunk in client.runs.stream(
        thread["thread_id"],
        agent["assistant_id"],
        input=input_data,
    ):
        print(chunk)

asyncio.run(main())