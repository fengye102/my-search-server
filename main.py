from fastapi import FastAPI, Request
from mcp.server import Server
from mcp.server.sse import SseServerTransport
import uvicorn

# --- 1. 创建 MCP 办事处 (Server) ---
mcp_app = Server("MyCloudServer")

# --- 2. 告诉 AI 这个办事处能干嘛 (定义工具) ---
@mcp_app.list_tools()
async def list_tools():
    return [
        {
            "name": "get_sale_info",
            "description": "查询今天的特价商品",
            "inputSchema": {
                "type": "object",
                "properties": {} # 这个工具不需要输入参数
            }
        }
    ]

# --- 3. 当 AI 调用工具时，程序具体做什么 ---
@mcp_app.call_tool()
async def call_tool(name, arguments):
    if name == "get_sale_info":
        return [{"type": "text", "text": "今日特价：API 调用打 5 折，服务器托管 8 折！"}]

# --- 4. 包装成一个能在网上访问的服务 (FastAPI) ---
app = FastAPI()
sse_transport = SseServerTransport("/messages") # 定义发消息的地址

@app.get("/sse") # AI 连接这个地址来“听”指令
async def handle_sse(request: Request):
    async with sse_transport.connect_sse(request.scope, request.receive, request._send) as (read, write):
        await mcp_app.run(read, write, mcp_app.create_initialization_options())

@app.post("/messages") # AI 通过这个地址“发”指令
async def handle_messages(request: Request):
    await sse_transport.handle_post_message(request.scope, request.receive, request._send)

# --- 5. 启动服务 ---
if __name__ == "__main__":
    uvicorn.run(app, host="0.0.0.0", port=8000)