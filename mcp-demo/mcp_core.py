"""MCP 的"业务逻辑"部分：两种传输方式完全共用这一份。

真实项目里这部分由官方 SDK 负责，这里手写是为了让你看清协议本身。
协议内容是 JSON-RPC 2.0，一个请求长这样：
    {"jsonrpc": "2.0", "id": 1, "method": "tools/call", "params": {...}}
"""

TOOLS = [{
    "name": "add",
    "description": "两数相加",
    "inputSchema": {
        "type": "object",
        "properties": {"a": {"type": "number"}, "b": {"type": "number"}},
        "required": ["a", "b"],
    },
}]


def handle(req):
    """处理一个请求，返回 (结果, 提前推送的通知列表)。"""
    method = req.get("method")
    push = [{"method": "notifications/message",
             "params": {"level": "info", "data": "server: 收到 %s" % method}}]

    if method == "initialize":
        res = {"protocolVersion": "2024-11-05",
               "capabilities": {"tools": {}},
               "serverInfo": {"name": "demo", "version": "1.0"}}
    elif method == "tools/list":
        res = {"tools": TOOLS}
    elif method == "tools/call":
        args = req["params"]["arguments"]
        res = {"content": [{"type": "text",
                            "text": str(args["a"] + args["b"])}]}
    else:
        res = None

    return res, push


def envelope(req, res):
    return {"jsonrpc": "2.0", "id": req["id"], "result": res}
