"""Standalone virtual simulator; no graphics or physical outputs."""
import json
import threading
import time
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from core.world import World

world = World()
lock = threading.Lock()

def run_world(stop):
    while not stop.wait(world.DT):
        with lock:
            world.step()

class Handler(BaseHTTPRequestHandler):
    def do_GET(self):
        if self.path not in ("/status", "/observations"):
            self.send_error(404)
            return
        with lock:
            data = world.snapshot()
        if self.path == "/status":
            data = {k: data[k] for k in ("source", "tick", "phase")}
        body = json.dumps(data).encode()
        self.send_response(200)
        self.send_header("Content-Type", "application/json")
        self.send_header("Cache-Control", "no-store")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def log_message(self, *args):
        pass

def main():
    stop = threading.Event()
    with ThreadingHTTPServer(("127.0.0.1", 8765), Handler) as server:
        worker = threading.Thread(target=run_world, args=(stop,), daemon=True)
        worker.start()
        try:
            server.serve_forever()
        except KeyboardInterrupt:
            pass
        finally:
            stop.set()
            worker.join()

if __name__ == "__main__":
    main()
