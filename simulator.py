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

    def do_POST(self):
        if self.path != "/command":
            self.send_error(404)
            return
        length = int(self.headers.get("Content-Length", "0"))
        try:
            payload = json.loads(self.rfile.read(length).decode("utf-8"))
        except (ValueError, UnicodeDecodeError):
            self.send_error(400, "invalid_json")
            return
        phase = payload.get("phase")
        lease_id = payload.get("lease_id")
        ttl_s = payload.get("ttl_s", 0.0)
        if not isinstance(phase, str) or not isinstance(lease_id, str) or not lease_id:
            self.send_error(400, "invalid_command")
            return
        try:
            ttl = float(ttl_s)
        except (TypeError, ValueError):
            self.send_error(400, "invalid_ttl")
            return
        if ttl <= 0.0 or ttl > 10.0:
            self.send_error(403, "expired_or_out_of_bounds_ttl")
            return
        with lock:
            safe = world.set_external_phase(phase, time.monotonic() + ttl)
        resp = json.dumps({"accepted": True, "phase": safe}).encode()
        self.send_response(200)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(resp)))
        self.end_headers()
        self.wfile.write(resp)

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
