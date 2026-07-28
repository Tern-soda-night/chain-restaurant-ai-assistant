# Agent Plugin Example

本目录演示如何把 MCP Tools 适配成 Agent 可注册的工具。`AgentPluginApi` 和 `McpClient` 均为最小接口，真实接入时由目标平台提供实现。

这种写法刻意不依赖某个 Agent 框架，也没有远端 URL、鉴权值或网络副作用。插件只负责三件事：注册工具、转发参数、把异常整理成 Agent 可读结果。业务数据和匹配规则仍由 MCP Server 管理。

类型检查：

```bash
npm install
npm run check
npm test
```
