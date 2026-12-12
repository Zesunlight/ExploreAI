"""用官方 SDK 写客户端 —— 对比 client.py。

    pip install mcp
    python3.15 client_sdk.py

注意 SDK 客户端是 asyncio 的：stdio_client 负责拉起子进程 + 接管管道，
ClientSession 负责握手和收发，你只管 await 调工具。
"""
import asyncio
import sys

from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client


async def main():
    params = StdioServerParameters(command=sys.executable, args=["server_sdk.py"])

    async with stdio_client(params) as (read, write):
        async with ClientSession(read, write) as session:
            await session.initialize()                      # 握手，SDK 自动做

            tools = await session.list_tools()
            print("工具:", [t.name for t in tools.tools])

            result = await session.call_tool("add", {"a": 2, "b": 3})
            print("add(2,3) =", result.content[0].text)


asyncio.run(main())
