import asyncio
import httpx

from app.agent.mcp_client import (
    connect_mcp,
    get_agent_tools,
    execute_tool
)


async def main():

    async with httpx.AsyncClient() as client:

        response = await client.post(
            "http://127.0.0.1:8000/api/eval/token",
            json={
                "diet": "veg",
                "allergens": ["peanut"],
                "city": "Bengaluru",
                "budget": 500
            }
        )

        response.raise_for_status()
        token = response.json()["token"]

    print("Evaluation user authenticated")

    async with connect_mcp(token) as session:

        tools = await get_agent_tools(session)

        print("\nAgent tools:")

        for tool in tools:
            print("-", tool["function"]["name"])

        result = await execute_tool(
            session,
            "view_cart",
            {}
        )

        print("\nCart:", result)

        assert result["total"] == 0

        assert not any(
            tool["function"]["name"] == "place_order"
            for tool in tools
        )

        print("\nAGENT MCP CONNECTION TEST PASSED")


asyncio.run(main())
