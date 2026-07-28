export type ToolResult = { content: Array<{ type: "text"; text: string }>; isError?: boolean }

export interface McpClient {
  callTool(name: string, args: Record<string, unknown>): Promise<unknown>
}

export interface AgentPluginApi {
  registerTool(tool: {
    name: string
    label: string
    description: string
    parameters: Record<string, unknown>
    execute(args: Record<string, unknown>): Promise<ToolResult>
  }): void
}

const shopParameter = {
  type: "object",
  properties: { shop_name: { type: "string", description: "门店全称、简称或关键词" } },
  required: ["shop_name"],
}

function asResult(value: unknown): ToolResult {
  const result = value as { ok?: boolean }
  return {
    content: [{ type: "text", text: JSON.stringify(value, null, 2) }],
    isError: result?.ok === false,
  }
}

export function registerLanternRestaurantTools(api: AgentPluginApi, mcp: McpClient): void {
  const register = (name: string, label: string, description: string, parameters: Record<string, unknown>) => {
    api.registerTool({
      name: `lantern_${name}`,
      label,
      description,
      parameters,
      async execute(args) {
        try {
          return asResult(await mcp.callTool(name, args))
        } catch (error) {
          const message = error instanceof Error ? error.message : "未知错误"
          return asResult({ ok: false, error: { code: "MCP_CALL_FAILED", message } })
        }
      },
    })
  }

  register("get_restaurant_info", "门店信息", "查询地址、电话和营业时间", shopParameter)
  register("get_specialty_info", "招牌菜", "查询推荐菜和演示酒水", {
    ...shopParameter,
    properties: { ...shopParameter.properties, top_n: { type: "integer", minimum: 1, maximum: 20 } },
  })
  register("get_wifi_info", "演示 Wi-Fi", "查询虚构 Wi-Fi 信息", shopParameter)
  register("get_latest_news", "最新活动", "查询品牌或门店演示活动", {
    type: "object",
    properties: { shop_name: { type: "string" }, top_n: { type: "integer", minimum: 1, maximum: 20 } },
  })
}
