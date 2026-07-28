"""Lantern Restaurant Demo MCP server. Run with: python3 app.py"""
from mcp.server.fastmcp import FastMCP

from service import RestaurantService

mcp = FastMCP("lantern-restaurant-demo")
service = RestaurantService()


@mcp.tool()
def get_restaurant_info(shop_name: str) -> dict:
    """查询门店地址、电话和营业时间。支持简称和别名。"""
    return service.restaurant_info(shop_name)


@mcp.tool()
def get_specialty_info(shop_name: str, top_n: int = 5) -> dict:
    """查询门店招牌菜和演示酒水。只读。"""
    return service.specialty_info(shop_name, top_n)


@mcp.tool()
def get_wifi_info(shop_name: str) -> dict:
    """查询虚构演示 Wi-Fi 信息。"""
    return service.wifi_info(shop_name)


@mcp.tool()
def get_latest_news(shop_name: str | None = None, top_n: int = 5) -> dict:
    """查询品牌或指定门店的最新演示活动。"""
    return service.latest_news(shop_name, top_n)


if __name__ == "__main__":
    mcp.run(transport="stdio")
