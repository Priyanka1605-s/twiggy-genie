import asyncio
import httpx

from mcp import ClientSession
from mcp.client.streamable_http import streamablehttp_client


BASE_URL = "http://127.0.0.1:8000"


async def main():
    async with httpx.AsyncClient() as client:
        response = await client.post(
            f"{BASE_URL}/api/eval/token",
            json={
                "diet": "veg",
                "allergens": ["peanut"],
                "city": "Bengaluru",
                "budget": 500,
            },
        )
        response.raise_for_status()
        token = response.json()["token"]

    print("Evaluation token generated successfully")

    async with streamablehttp_client(
        f"{BASE_URL}/mcp",
        headers={"Authorization": f"Bearer {token}"},
    ) as (read, write, _):

        async with ClientSession(read, write) as session:
            await session.initialize()
            print("MCP connection successful")

            result = await session.list_tools()

            print(f"\nTotal MCP tools: {len(result.tools)}")

            for tool in result.tools:
                print(f" - {tool.name}")

            print("\nTesting view_cart...")

            cart = await session.call_tool(
                "view_cart",
                arguments={},
            )

            print(cart.model_dump_json(indent=2))

            assert not cart.isError, "view_cart failed"

            print("\nMCP smoke test passed")


if __name__ == "__main__":
    asyncio.run(main())
