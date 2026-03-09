import asyncio
from langgraph_sdk import get_client

async def main():
    client = get_client(url="http://localhost:8000")

    assistants = await client.assistants.search()
    agent = assistants[0]

    thread = await client.threads.create()

    # Test with a simple greeting
    input_data = {
        "messages": [
            {"role": "human", "content": "hi"}
        ]
    }

    print("Testing with: 'hi'")
    print("-" * 50)
    
    async for chunk in client.runs.stream(
        thread["thread_id"],
        agent["assistant_id"],
        input=input_data,
    ):
        if chunk.event == "values" and chunk.data.get("messages"):
            last_message = chunk.data["messages"][-1]
            if last_message.get("type") == "ai" and last_message.get("content"):
                print(f"Agent: {last_message['content']}")

asyncio.run(main())
