"""Offline acceptance smoke test for all four read-only tools."""
import json
import sys
from pathlib import Path

ROOT = Path(__file__).parents[1]
sys.path.insert(0, str(ROOT / "mcp-server"))
from service import RestaurantService  # noqa: E402


def main() -> None:
    service = RestaurantService()
    cases = [
        ("get_restaurant_info", service.restaurant_info("国贸附近")),
        ("get_specialty_info", service.specialty_info("丰台")),
        ("get_wifi_info", service.wifi_info("朝阳店")),
        ("get_latest_news", service.latest_news("海淀")),
    ]
    for name, result in cases:
        assert result["ok"], f"{name} failed: {result}"
        print(f"PASS {name}: {json.dumps(result, ensure_ascii=False)}")
    missing = service.restaurant_info("火星店")
    assert not missing["ok"] and missing["error"]["code"] == "STORE_NOT_FOUND"
    print("PASS unknown-store error path")
    print("All smoke checks passed; no network calls are made.")


if __name__ == "__main__":
    main()
