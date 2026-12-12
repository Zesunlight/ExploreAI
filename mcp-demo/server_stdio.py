"""传输方式一：stdio。

AI 应用启动本机进程，消息走进程的 stdin（进）和 stdout（出）。
不需要端口，不需要认证，一对一，进程随应用启动、随应用退出。
"""
import json
import sys

from mcp_core import envelope, handle

# 注意：stdout 被协议占用了，所以日志只能写 stderr，否则会污染消息流
print("server: stdio 模式启动，等待 stdin", file=sys.stderr, flush=True)

for line in sys.stdin:            # 每行一个 JSON 消息
    line = line.strip()
    if not line:
        continue
    req = json.loads(line)
    res, push = handle(req)

    for note in push:             # 服务端主动推的消息，先于结果发出
        print(json.dumps({"jsonrpc": "2.0", **note}), flush=True)
    if res is not None:
        print(json.dumps(envelope(req, res)), flush=True)
