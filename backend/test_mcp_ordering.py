import asyncio
import time
import httpx

from mcp import ClientSession
from mcp.client.streamable_http import streamablehttp_client


BASE_URL = "http://127.0.0.1:8000"


async def main():
    started = time.perf_counter()
    passed = 0

    async with httpx.AsyncClient() as client:
        response = await client.get(f"{BASE_URL}/mcp")
        assert response.status_code == 401
        print("PASS: Unauthenticated access blocked")
        passed += 1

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

    async with streamablehttp_client(
        f"{BASE_URL}/mcp",
        headers={"Authorization": f"Bearer {token}"},
    ) as (read, write, _):

        async with ClientSession(read, write) as session:
            await session.initialize()

            async def call(name, arguments=None, expect_error=False):
                nonlocal passed

                result = await session.call_tool(
                    name,
                    arguments=arguments or {},
                )

                if expect_error:
                    assert result.isError, (
                        f"{name}: expected rejection"
                    )
                    print(f"PASS: {name} rejected invalid request")
                    passed += 1
                    return None

                assert not result.isError, (
                    f"{name} failed: {result.content}"
                )

                print(f"PASS: {name}")
                passed += 1
                return result.structuredContent

            search = await call(
                "search_restaurants",
                {"max_price": 250, "limit": 5},
            )

            assert search["count"] > 0
            print("Restaurants found:", search["count"])

            await call(
                "get_menu",
                {"restaurant_id": "R001"},
            )

            await call(
                "add_to_cart",
                {"dish_id": "D0002", "quantity": 1},
                expect_error=True,
            )

            await call(
                "add_to_cart",
                {"dish_id": "D0009", "quantity": 2},
            )

            cart = await call("view_cart")

            assert cart["total"] == 456
            assert cart["within_budget"] is True

            print("Cart total:", cart["total"])

            preview = await call("preview_order")

            assert preview["requires_confirmation"] is True

            confirmation_id = preview["confirmation_id"]

            await call(
                "place_order",
                {
                    "confirmation_id": confirmation_id,
                    "confirmed": False,
                },
                expect_error=True,
            )

            order = await call(
                "place_order",
                {
                    "confirmation_id": confirmation_id,
                    "confirmed": True,
                },
            )

            assert order["total"] == 456

            order_id = order["order_id"]

            print("Order status:", order["status"])

            await call(
                "place_order",
                {
                    "confirmation_id": confirmation_id,
                    "confirmed": True,
                },
                expect_error=True,
            )

            await call(
                "track_order",
                {"order_id": order_id},
            )

            cancelled = await call(
                "cancel_order",
                {"order_id": order_id},
            )

            assert cancelled["status"] == "CANCELLED"

            cart = await call("view_cart")
            assert cart["total"] == 0

    elapsed = time.perf_counter() - started

    print("\n" + "=" * 45)
    print("MCP END-TO-END TEST RESULTS")
    print("=" * 45)
    print("Passed checks:", passed)
    print("Elapsed seconds:", round(elapsed, 2))
    print("ALL TESTS PASSED")


if __name__ == "__main__":
    asyncio.run(main())
