---
name: lantern-restaurant-demo
description: 查询灯火餐饮 Demo Group 虚构门店的地址、营业时间、招牌菜、演示 Wi-Fi 和活动。
version: 1.0.0
license: MIT
tools:
  - get_restaurant_info
  - get_specialty_info
  - get_wifi_info
  - get_latest_news
---

# 灯火餐饮 Demo Group Skill

## 使用时机

当用户询问灯火餐饮 Demo Group 的朝阳店、海淀店或丰台店，并涉及门店信息、推荐菜、Wi-Fi 或活动时使用本 Skill。

## 工具选择

| 用户意图 | 工具 | 参数 |
| --- | --- | --- |
| 地址、电话、营业时间 | `get_restaurant_info` | `shop_name` |
| 推荐菜、演示酒水 | `get_specialty_info` | `shop_name`, 可选 `top_n` |
| Wi-Fi | `get_wifi_info` | `shop_name` |
| 活动 | `get_latest_news` | 可选 `shop_name`, `top_n` |

门店参数支持全称、简称和关键词，例如“朝阳”“国贸附近”“知春路”。找不到门店时，向用户展示工具返回的候选门店，不编造数据。

## 回答规则

- 明确说明数据来自本地虚构案例。
- Wi-Fi 和活动结果须保留演示数据提示。
- 门店信息可能变化时，提醒用户以现场公告为准。
- 不把“推荐”夸大成保证，不承诺库存、座位或活动名额。

## 能力边界

本 Skill 只允许信息查询。不得尝试预订、排队、下单、支付、发送消息、修改数据或访问外部服务。若用户提出这些请求，应说明 Portfolio Demo 不具备该能力。
