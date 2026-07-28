import assert from "node:assert/strict"
import { registerLanternRestaurantTools, type AgentPluginApi, type McpClient } from "../index.js"

type RegisteredTool = Parameters<AgentPluginApi["registerTool"]>[0]

const tools: RegisteredTool[] = []
const api: AgentPluginApi = { registerTool: (tool) => tools.push(tool) }
const calls: Array<{ name: string; args: Record<string, unknown> }> = []
const mcp: McpClient = {
  async callTool(name, args) {
    calls.push({ name, args })
    if (name === "throws") throw new Error("offline test failure")
    if (name === "get_specialty_info") return { ok: false, error: { code: "INVALID_ARGUMENT" } }
    return { ok: true, data: { name } }
  },
}

registerLanternRestaurantTools(api, mcp)
assert.equal(tools.length, 4)
assert.deepEqual(tools.map((tool) => tool.name), [
  "lantern_get_restaurant_info",
  "lantern_get_specialty_info",
  "lantern_get_wifi_info",
  "lantern_get_latest_news",
])

const restaurant = tools[0]
await restaurant.execute({ shop_name: "海淀", top_n: 3 })
assert.deepEqual(calls[0], { name: "get_restaurant_info", args: { shop_name: "海淀", top_n: 3 } })

const specialty = tools[1]
const failed = await specialty.execute({ shop_name: "海淀", top_n: "many" })
assert.equal(failed.isError, true)

const failingClient: McpClient = { callTool: async () => { throw new Error("network unavailable") } }
const errorTools: RegisteredTool[] = []
registerLanternRestaurantTools({ registerTool: (tool) => errorTools.push(tool) }, failingClient)
const exceptionResult = await errorTools[0].execute({ shop_name: "海淀" })
assert.equal(exceptionResult.isError, true)
assert.match(exceptionResult.content[0].text, /MCP_CALL_FAILED/)

console.log("Plugin behavior tests passed")
