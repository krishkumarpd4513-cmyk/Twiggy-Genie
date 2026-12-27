import asyncio
from fastmcp import Client

async def main():
    async with Client("http://127.0.0.1:8001/mcp") as client:
        result = await client.call_tool(
            "place_order",
            {
                "user_id": 1,
                "confirm": False
            }
        )

        print("\n===== PLACE ORDER RESULT =====")
        print(result.data)

asyncio.run(main())