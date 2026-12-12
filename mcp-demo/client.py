"""客户端：两个 demo 发出同样的三个请求，收到同样的结果。

    python client.py stdio
    python client.py http
"""
import json
import subprocess
import sys
import urllib.request

PY = sys.executable
REQUESTS = [
    {"jsonrpc": "2.0", "id": 1, "method": "initialize", "params": {}},
    {"jsonrpc": "2.0", "id": 2, "method": "tools/list", "params": {}},
    {"jsonrpc": "2.0", "id": 3, "method": "tools/call",
     "params": {"name": "add", "arguments": {"a": 2, "b": 3}}},
]


def show(msg):
    if "method" in msg:                       # 服务端主动推的通知
        print("  [推送] %s" % msg["params"]["data"])
    else:
        print("  [结果] %s" % json.dumps(msg["result"], ensure_ascii=False))


def run_stdio():
    print("=== stdio：自己拉起子进程 ===")
    # 关键差别就在这一行：服务器是客户端的子进程，管道直连
    proc = subprocess.Popen(
        [PY, "server_stdio.py"],
        stdin=subprocess.PIPE, stdout=subprocess.PIPE, text=True,
    )
    for req in REQUESTS:
        print("→ %s" % req["method"])
        proc.stdin.write(json.dumps(req) + "\n")
        proc.stdin.flush()
        while True:                           # 读掉通知，直到拿到对应 id 的结果
            msg = json.loads(proc.stdout.readline())
            show(msg)
            if msg.get("id") == req["id"]:
                break
    proc.stdin.close()
    proc.wait()
    print("子进程已退出\n")


def run_http():
    print("=== HTTP/SSE：连一个已经在跑的服务器 ===")
    # 关键差别：这里不启动任何东西，服务器得事先起来
    stream = urllib.request.urlopen("http://127.0.0.1:8765/sse")
    for req in REQUESTS:
        print("→ %s" % req["method"])
        urllib.request.urlopen(urllib.request.Request(
            "http://127.0.0.1:8765/messages",
            data=json.dumps(req).encode(),
            headers={"Content-Type": "application/json"},
        ), timeout=5).read()
        while True:                           # 从 SSE 长连接里读
            line = stream.readline().decode().strip()
            if not line.startswith("data: "):
                continue
            msg = json.loads(line[6:])
            show(msg)
            if msg.get("id") == req["id"]:
                break
    stream.close()


if __name__ == "__main__":
    run_stdio() if sys.argv[1] == "stdio" else run_http()
