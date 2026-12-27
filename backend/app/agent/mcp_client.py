import os
from contextlib import asynccontextmanager

from mcp import ClientSession
from mcp.client.streamable_http import streamablehttp_client


@asynccontextmanager
async def connect_mcp(token: str):
    port = os.getenv("PORT", "8000")

    url = os.getenv(
        "MCP_URL",
        f"http://127.0.0.1:{port}/mcp"
    )

    headers = {
        "Authorization": f"Bearer {token}"
    }

    async with streamablehttp_client(
        url,
        headers=headers
    ) as (read, write, _):

        async with ClientSession(read, write) as session:
            await session.initialize()
            yield session


async def get_agent_tools(session):
    result = await session.list_tools()

    tools = []

    for tool in result.tools:

        # Order placement is controlled by backend confirmation logic.
        if tool.name == "place_order":
            continue

        tools.append({
            "type": "function",
            "function": {
                "name": tool.name,
                "description": tool.description or "",
                "parameters": tool.inputSchema
            }
        })

    return tools


async def execute_tool(session, name, arguments):

    if name == "place_order":
        raise ValueError(
            "Order placement requires explicit backend confirmation."
        )

    result = await session.call_tool(
        name,
        arguments=arguments
    )

    if result.structuredContent is not None:
        return result.structuredContent

    return {
        "is_error": bool(result.isError),
        "content": [
            item.model_dump(mode="json")
            for item in result.content
        ]
    }
