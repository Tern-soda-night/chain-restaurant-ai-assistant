# 架构设计

## 分层职责

```mermaid
flowchart LR
    U[用户问题] --> A[Agent Runtime]
    A --> S[Skill 指令层]
    S --> P[Agent Plugin 适配层]
    P --> M[MCP Server 协议层]
    M --> D[本地 JSON 数据层]
    M --> P
    P --> A
```

| 层 | 负责 | 不负责 |
| --- | --- | --- |
| Skill | 识别意图、选择工具、约束回答方式 | 数据查询、协议传输 |
| Agent Plugin | 把目标 Agent 的工具 API 映射到 MCP 调用 | 业务规则和数据维护 |
| MCP Server | 暴露稳定工具契约、匹配门店、整理错误 | 用户对话编排 |
| JSON 数据 | 保存可审计的虚构门店、菜单、活动 | 运行逻辑 |

## 一次查询的路径

1. Skill 根据“海淀店几点营业”选择 `get_restaurant_info`。
2. Plugin 把 `shop_name` 参数交给 MCP Client。
3. MCP Server 规范化输入，按全称、简称、别名、包含关系和相似度排序。
4. 服务层从本地 JSON 组装结构化结果。
5. 未匹配时返回 `STORE_NOT_FOUND` 和候选门店，不抛出业务堆栈。

## 数据模型

门店用稳定的演示 ID 关联菜单和活动。`store_id: "*"` 表示所有门店共享菜品，活动的 `scope: "brand"` 表示品牌级活动。这样可以避免在每家门店重复维护公共数据。

## 技术选择

- Python 3：适合快速实现数据处理、测试和本地运行。
- FastMCP：使用 MCP 官方 Python SDK 的高层接口，减少协议样板代码。
- stdio transport：本地演示无需开放端口、鉴权或外部网络。
- TypeScript 最小接口：展示平台适配思路，同时不绑定任何真实 Agent 产品。
- `unittest`：Python 标准库即可运行，降低测试依赖。
