# Chain Restaurant AI Assistant

一个完全脱敏、可本地运行的连锁餐饮 AI Assistant Portfolio Demo：用 Skill 约束对话，用 MCP Server 把门店业务数据封装为只读 Tools，再用 Agent Plugin 适配用户入口。

> 本项目是基于真实企业数字化实践重新设计的脱敏案例。所有品牌、门店、人员、接口、域名和业务数据均为虚构；本仓库不包含原公司的生产代码、凭证或内部数据，也不代表原公司官方项目。

## 解决的问题

连锁餐饮的信息通常分散在门店表、菜单表和活动表中。AI 如果没有稳定的数据契约，容易混淆门店、编造营业时间，或把信息查询误扩展成下单等副作用操作。本 Demo 展示如何在不连接外部 SaaS 的前提下，建立可测试的查询闭环。

## 架构

```mermaid
flowchart LR
    U[用户] --> SK[Skill: 意图与边界]
    SK --> PL[Agent Plugin: 工具适配]
    PL --> MCP[MCP Server: 4 个只读 Tools]
    MCP --> DATA[(本地 JSON)]
```

## 四项能力

| Tool | 用途 | 示例 |
| --- | --- | --- |
| `get_restaurant_info` | 地址、电话、营业时间 | “海淀店周末几点营业？” |
| `get_specialty_info` | 推荐菜、演示酒水 | “丰台店有什么招牌菜？” |
| `get_wifi_info` | 演示 Wi-Fi | “朝阳店 Wi-Fi 是什么？” |
| `get_latest_news` | 品牌或门店活动 | “海淀店最近有什么活动？” |

门店支持全称、简称、别名和模糊关键词。不存在的门店返回 `STORE_NOT_FOUND` 与候选项，不返回堆栈。

## 目录

```text
skill/                  Skill 指令与工具契约
mcp-server/             Python FastMCP Server、本地 JSON、单元测试
agent-plugin-example/   平台无关的 TypeScript 工具注册适配示例
docs/                   架构、案例复盘、安全与面试材料
scripts/smoke_test.py   离线端到端烟测
```

## 本地运行

```bash
cd chain-restaurant-ai-assistant
python3 -m venv .venv
source .venv/bin/activate
python3 -m pip install -r mcp-server/requirements.txt
python3 -m unittest discover -s mcp-server/tests -p 'test_*.py'
python3 scripts/smoke_test.py
python3 mcp-server/app.py
```

最后一条命令以 MCP stdio 方式运行，交给支持 MCP 的本地客户端启动即可；服务本身不会监听公网端口，也不会发起外部请求。要检查 TypeScript 适配器：

`skill/skill.json` 中的 `mcp-server/app.py` 是相对于仓库根目录的启动路径。接入其他 MCP 客户端时，可以将它替换为当前机器上的绝对路径。

```bash
cd agent-plugin-example
npm install
npm run check
npm test
```

## 示例返回

调用 `get_restaurant_info("国贸附近")` 会返回：

```json
{
  "ok": true,
  "data": {
    "short_name": "朝阳店",
    "phone": "010-00000001",
    "hours": {"weekday": "11:00-14:00, 17:00-22:30", "weekend": "11:00-22:30"}
  }
}
```

## 我的角色与贡献

我将自己定位为“产品经理 / AI 自动化方案设计者，能够借助 AI 完成代码实现、调试和端到端落地”，而不是专业后端工程师。具体贡献包括：

- 定义业务需求、用户问题和只读产品范围。
- 设计 Skill / MCP / Agent Plugin 的分层架构和工具契约。
- 设计多门店、公共菜品、门店活动的数据模型。
- 借助 AI 完成 Python 与 TypeScript 实现、调试和测试。
- 完成端到端烟测、错误路径验证和安全边界梳理。

## 项目状态

**Portfolio Demo**：只使用本地虚构数据，不连接生产环境。后续可扩展为真实数据适配器、权限分级、缓存、观测和多租户配置，但这些都应在单独的安全评审后进行。

更多产品复盘见 [`docs/CASE_STUDY.md`](docs/CASE_STUDY.md)。
