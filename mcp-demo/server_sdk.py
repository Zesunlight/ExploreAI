"""用官方 SDK 写同一个服务器 —— 对比 server_stdio.py。

    pip install mcp
    python3.15 server_sdk.py        # 等价于 client.py stdio 里那个子进程

之前手写的 initialize / tools/list / tools/call 三个分支、
JSON Schema、JSON-RPC 信封、stdout 逐行读写，SDK 全包了。
"""
from mcp.server.fastmcp import FastMCP

mcp = FastMCP("demo")


@mcp.tool()
def add(a: float, b: float) -> str:
    """两数相加"""          # 这行 docstring 就是给模型看的工具说明
    return str(a + b)       # 类型注解 a/b 自动变成 inputSchema


if __name__ == "__main__":
    mcp.run(transport="stdio")     # 换成 "streamable-http" 就是远程版
