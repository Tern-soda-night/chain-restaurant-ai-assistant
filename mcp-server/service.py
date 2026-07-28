"""Pure local-data service used by the MCP transport and tests."""
from __future__ import annotations

import json
import re
from difflib import SequenceMatcher
from pathlib import Path
from typing import Any

DATA_DIR = Path(__file__).parent / "data"


def _normalise(value: str) -> str:
    return re.sub(r"[\s\-_.·,，。/\\]+", "", value.strip().lower()).replace("店", "")


class RestaurantService:
    def __init__(self, data_dir: Path = DATA_DIR):
        self.data_dir = data_dir
        self.stores = self._read("stores.json")
        self.menu = self._read("menu.json")
        self.events = self._read("events.json")

    def _read(self, filename: str) -> list[dict[str, Any]]:
        with (self.data_dir / filename).open(encoding="utf-8") as stream:
            return json.load(stream)

    def _match(self, query: str) -> tuple[dict[str, Any] | None, list[str]]:
        query_norm = _normalise(query)
        if not query_norm:
            return None, []
        ranked: list[tuple[float, dict[str, Any]]] = []
        for store in self.stores:
            candidates = [store["name"], store["short_name"], *store.get("aliases", [])]
            scores = []
            for candidate in candidates:
                candidate_norm = _normalise(candidate)
                if query_norm == candidate_norm:
                    scores.append(1.0)
                elif query_norm in candidate_norm or candidate_norm in query_norm:
                    scores.append(0.88)
                else:
                    scores.append(SequenceMatcher(None, query_norm, candidate_norm).ratio())
            ranked.append((max(scores), store))
        ranked.sort(key=lambda item: item[0], reverse=True)
        best_score, best = ranked[0]
        if best_score < 0.55:
            return None, [item[1]["short_name"] for item in ranked[:3]]
        return best, [item[1]["short_name"] for item in ranked[:3]]

    @staticmethod
    def _error(code: str, message: str, **extra: Any) -> dict[str, Any]:
        return {"ok": False, "error": {"code": code, "message": message}, **extra}

    @classmethod
    def _parse_limit(cls, value: Any) -> tuple[int | None, dict[str, Any] | None]:
        try:
            limit = int(value)
        except (TypeError, ValueError, OverflowError):
            return None, cls._error("INVALID_ARGUMENT", "top_n 必须是 1 到 20 之间的整数。")
        if not 1 <= limit <= 20:
            return None, cls._error("INVALID_ARGUMENT", "top_n 必须是 1 到 20 之间的整数。")
        return limit, None

    def restaurant_info(self, shop_name: str) -> dict[str, Any]:
        store, suggestions = self._match(shop_name)
        if not store:
            return self._error("STORE_NOT_FOUND", f"未找到门店“{shop_name}”。", suggestions=suggestions)
        return {"ok": True, "tool": "get_restaurant_info", "data": {"name": store["name"], "short_name": store["short_name"], "address": store["address"], "phone": store["phone"], "hours": store["hours"]}}

    def specialty_info(self, shop_name: str, top_n: int = 5) -> dict[str, Any]:
        store, suggestions = self._match(shop_name)
        if not store:
            return self._error("STORE_NOT_FOUND", f"未找到门店“{shop_name}”。", suggestions=suggestions)
        limit, error = self._parse_limit(top_n)
        if error:
            return error
        items = [item for item in self.menu if item["store_id"] in ("*", store["id"])]
        items.sort(key=lambda item: item.get("recommendation", 0), reverse=True)
        return {"ok": True, "tool": "get_specialty_info", "store": store["short_name"], "data": items[:limit]}

    def wifi_info(self, shop_name: str) -> dict[str, Any]:
        store, suggestions = self._match(shop_name)
        if not store:
            return self._error("STORE_NOT_FOUND", f"未找到门店“{shop_name}”。", suggestions=suggestions)
        wifi = store["wifi"]
        return {"ok": True, "tool": "get_wifi_info", "store": store["short_name"], "data": {**wifi, "notice": "仅为虚构演示数据，不对应任何真实网络。"}}

    def latest_news(self, shop_name: str | None = None, top_n: int = 5) -> dict[str, Any]:
        scope = "全品牌"
        if shop_name:
            store, suggestions = self._match(shop_name)
            if not store:
                return self._error("STORE_NOT_FOUND", f"未找到门店“{shop_name}”。", suggestions=suggestions)
            scope = store["short_name"]
            events = [event for event in self.events if event["scope"] in ("brand", store["id"])]
        else:
            events = [event for event in self.events if event["scope"] == "brand"]
        limit, error = self._parse_limit(top_n)
        if error:
            return error
        return {"ok": True, "tool": "get_latest_news", "scope": scope, "data": events[:limit], "notice": "活动为虚构案例，实际安排以门店公告为准。"}
