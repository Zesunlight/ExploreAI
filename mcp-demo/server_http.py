"""传输方式二：HTTP + SSE。

服务器是一个常驻的独立进程，监听端口，任何客户端都能连。
客户端用 POST 发请求，服务器用 SSE（一条长连接）把结果流式推回来。
"""
import json
import queue
import threading
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

from mcp_core import envelope, handle

# 每个连上 /sse 的客户端一个队列，POST 收到的结果就往这些队列里塞
subscribers = []


class Handler(BaseHTTPRequestHandler):
    def do_GET(self):
        if self.path != "/sse":
            self.send_error(404)
            return
        q = queue.Queue()
        subscribers.append(q)
        print("server: 客户端连上 SSE，当前 %d 个" % len(subscribers), flush=True)

        self.send_response(200)
        self.send_header("Content-Type", "text/event-stream")
        self.end_headers()
        try:
            while True:                       # 长连接，循环往里写
                chunk = q.get()
                self.wfile.write(b"data: " + json.dumps(chunk).encode() + b"\n\n")
                self.wfile.flush()
        except (BrokenPipeError, ConnectionResetError):
            subscribers.remove(q)

    def do_POST(self):
        body = self.rfile.read(int(self.headers["Content-Length"]))
        req = json.loads(body)
        res, push = handle(req)

        for note in push:
            self.broadcast({"jsonrpc": "2.0", **note})
        if res is not None:
            self.broadcast(envelope(req, res))

        self.send_response(202)              # 已收下，结果走 SSE 推
        self.end_headers()

    @staticmethod
    def broadcast(msg):
        for q in subscribers:
            q.put(msg)

    def log_message(self, *args):            # 关掉默认的访问日志
        pass


if __name__ == "__main__":
    srv = ThreadingHTTPServer(("127.0.0.1", 8765), Handler)
    print("server: HTTP 模式启动，http://127.0.0.1:8765", flush=True)
    srv.serve_forever()
