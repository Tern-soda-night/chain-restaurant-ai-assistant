import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parents[1]))

from service import RestaurantService


class RestaurantServiceTests(unittest.TestCase):
    def setUp(self):
        self.service = RestaurantService()

    def test_full_name_and_alias_match(self):
        self.assertEqual(self.service.restaurant_info("海淀")["data"]["short_name"], "海淀店")
        self.assertEqual(self.service.restaurant_info("中关村附近")["data"]["short_name"], "海淀店")

    def test_specialties_include_shared_and_store_items(self):
        result = self.service.specialty_info("丰台店")
        names = {item["name"] for item in result["data"]}
        self.assertIn("味噌烤茄子", names)
        self.assertIn("炭火鸡腿串", names)

    def test_unknown_store_is_structured_error(self):
        result = self.service.wifi_info("不存在的门店")
        self.assertFalse(result["ok"])
        self.assertEqual(result["error"]["code"], "STORE_NOT_FOUND")
        self.assertNotIn("Traceback", str(result))

    def test_brand_news_without_store(self):
        result = self.service.latest_news()
        self.assertEqual(result["scope"], "全品牌")
        self.assertEqual(len(result["data"]), 1)

    def test_specialty_rejects_out_of_range_and_non_integer_limits(self):
        for value in (0, 21, "many"):
            with self.subTest(top_n=value):
                result = self.service.specialty_info("朝阳", value)
                self.assertFalse(result["ok"])
                self.assertEqual(result["error"]["code"], "INVALID_ARGUMENT")

    def test_latest_news_rejects_out_of_range_and_non_integer_limits(self):
        for value in (0, 21, "many"):
            with self.subTest(top_n=value):
                result = self.service.latest_news("朝阳", value)
                self.assertFalse(result["ok"])
                self.assertEqual(result["error"]["code"], "INVALID_ARGUMENT")


if __name__ == "__main__":
    unittest.main()
