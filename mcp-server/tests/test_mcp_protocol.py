import json
import sys
import unittest
from pathlib import Path

from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client

SERVER_DIR = Path(__file__).parents[1]


class McpProtocolTests(unittest.IsolatedAsyncioTestCase):
    async def test_tools_are_registered_and_callable(self):
        parameters = StdioServerParameters(
            command=sys.executable,
            args=[str(SERVER_DIR / "app.py")],
            cwd=str(SERVER_DIR),
        )
        async with stdio_client(parameters) as (read, write):
            async with ClientSession(read, write) as session:
                await session.initialize()
                listed = await session.list_tools()
                names = {tool.name for tool in listed.tools}
                expected = {
                    "get_restaurant_info",
                    "get_specialty_info",
                    "get_wifi_info",
                    "get_latest_news",
                }
                self.assertEqual(names, expected)

                calls = [
                    ("get_restaurant_info", {"shop_name": "国贸附近"}),
                    ("get_specialty_info", {"shop_name": "丰台"}),
                    ("get_wifi_info", {"shop_name": "朝阳"}),
                    ("get_latest_news", {"shop_name": "海淀"}),
                ]
                for name, arguments in calls:
                    response = await session.call_tool(name, arguments)
                    self.assertFalse(response.isError, name)
                    self.assertTrue(response.content, name)

                response = await session.call_tool("get_restaurant_info", {"shop_name": "火星店"})
                self.assertFalse(response.isError)
                payload = json.loads(response.content[0].text)
                self.assertFalse(payload["ok"])
                self.assertEqual(payload["error"]["code"], "STORE_NOT_FOUND")


if __name__ == "__main__":
    unittest.main()
