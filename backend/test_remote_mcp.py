import asyncio
import httpx
from mcp import ClientSession
from mcp.client.streamable_http import streamablehttp_client

BASE_URL = "https://twiggy-genie-backend-66qc.onrender.com"

async def main():
    async with httpx.AsyncClient(timeout=120) as client:
        response = await client.post(
            BASE_URL + "/api/eval/token",
            json={
                "diet": "veg",
                "allergens": ["peanut"],
                "city": "Bengaluru",
                "budget": 500
            }
        )
        response.raise_for_status()
        token = response.json()["token"]

    print("Authentication: PASSED")

    async with streamablehttp_client(
        BASE_URL + "/mcp",
        headers={"Authorization": f"Bearer {token}"}
    ) as (read, write, _):
        async with ClientSession(read, write) as session:
            await session.initialize()
            print("Remote MCP connection: PASSED")

            tools = await session.list_tools()
            print("Available tools:", len(tools.tools))

            for tool in tools.tools:
                print("-", tool.name)

            result = await session.call_tool("view_cart", {})
            assert not result.isError
            print("View cart: PASSED")

            result = await session.call_tool(
                "search_restaurants",
                {"max_price": 300, "limit": 3}
            )
            assert not result.isError
            print("Restaurant search: PASSED")

    print("REMOTE MCP TEST COMPLETED")

asyncio.run(main())
