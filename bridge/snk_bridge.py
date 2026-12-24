#!/usr/bin/env python3
"""SNK Bridge: local, read-only ELM-compatible USB serial telemetry.
Requires Python 3 and pyserial. Never exposes a raw command endpoint.
"""
import argparse
import json
import math
import secrets
import time
from http.server import HTTPServer, BaseHTTPRequestHandler
from urllib.parse import urlsplit

HOST = "127.0.0.1"
PORT = 8765
ORIGIN = "https://alxs13.github.io"
PIDS = {"0C": ("rpm", 2, lambda a: (a[0]*256+a[1])/4),
        "0D": ("speed", 1, lambda a: a[0]),
        "05": ("coolant", 1, lambda a: a[0]-40),
        "04": ("load", 1, lambda a: a[0]*100/255),
        "0F": ("intake", 1, lambda a: a[0]-40),
        "11": ("throttle", 1, lambda a: a[0]*100/255),
        "0B": ("map", 1, lambda a: a[0]),
        "10": ("maf", 2, lambda a: (a[0]*256+a[1])/100)}
ALLOWED = {"ATZ","ATE0","ATL0","ATS0","ATH0","ATSP0","0100"} | {"01"+k for k in PIDS}

def decode(raw, pid):
    _, length, convert = PIDS[pid]
    vals = []
    for line in raw.replace(">", "\r").splitlines():
        h = "".join(line.upper().split())
        if not h.startswith("41"+pid) or len(h) != 4+length*2:
            continue
        try:
            vals.append(convert(bytes.fromhex(h[4:])))
        except ValueError:
            continue
    return vals[0] if vals and all(x == vals[0] for x in vals) else None

class Adapter:
    def __init__(self, port):
        self.port = port
        self.supported = []
    def command(self, cmd):
        if cmd not in ALLOWED:
            raise ValueError("Not allowed")
        self.port.reset_input_buffer()
        self.port.write((cmd+"\r").encode("ascii"))
        self.port.flush()
        data = bytearray()
        deadline = time.monotonic() + (15 if cmd == "0100" else 5)
        while time.monotonic() < deadline:
            data.extend(self.port.read(256))
            if b">" in data:
                return data.decode("ascii", errors="replace")
            if len(data) > 32768:
                break
        raise TimeoutError("Adapter response not completed")
    def initialize(self):
        ident = self.command("ATZ").upper()
        if not any(x in ident for x in ("ELM327","STN","OBDLINK")):
            raise RuntimeError("ELM-compatible adapter not identified")
        for cmd in ("ATE0","ATL0","ATS0","ATH0","ATSP0"):
            if "OK" not in self.command(cmd).upper():
                raise RuntimeError("Adapter configuration failed")
        masks = []
        for line in self.command("0100").replace(">", "\r").splitlines():
            h = "".join(line.upper().split())
            if len(h) == 12 and h.startswith("4100"):
                try:
                    masks.append(int(h[4:], 16))
                except ValueError:
                    pass
        self.supported = [p for p in PIDS if any(m & (1 << (32-int(p,16))) for m in masks)]
        if not self.supported:
            raise RuntimeError("No supported generic OBD-II PIDs")
    def sample(self):
        values = {}
        for pid in self.supported:
            v = decode(self.command("01"+pid), pid)
            if v is not None and math.isfinite(v):
                values[PIDS[pid][0]] = v
            time.sleep(.12)
        return values

def make_handler(adapter, token):
    class Handler(BaseHTTPRequestHandler):
        def log_message(self, *_):
            pass
        def valid_origin(self):
            return self.headers.get("Host") == f"{HOST}:{PORT}" and self.headers.get("Origin") == ORIGIN
        def response(self, status, body=None):
            self.send_response(status)
            self.send_header("Cache-Control", "no-store")
            self.send_header("X-Content-Type-Options", "nosniff")
            if self.valid_origin():
                self.send_header("Access-Control-Allow-Origin", ORIGIN)
                self.send_header("Vary", "Origin")
                self.send_header("Access-Control-Allow-Methods", "GET, OPTIONS")
                self.send_header("Access-Control-Allow-Headers", "Authorization")
                if self.headers.get("Access-Control-Request-Private-Network") == "true":
                    self.send_header("Access-Control-Allow-Private-Network", "true")
            data = b"" if body is None else json.dumps(body, allow_nan=False).encode()
            self.send_header("Content-Type", "application/json")
            self.send_header("Content-Length", str(len(data)))
            self.end_headers()
            try:
                self.wfile.write(data)
            except (BrokenPipeError, ConnectionResetError):
                pass
        def do_OPTIONS(self):
            self.response(204 if self.valid_origin() else 403)
        def do_GET(self):
            auth = self.headers.get("Authorization", "")
            if not self.valid_origin() or not secrets.compare_digest(auth.encode("utf-8"), ("Bearer "+token).encode("utf-8")):
                return self.response(403, {"error":"Forbidden"})
            if self.path == "/v1/status":
                return self.response(200, {"schema":"SNK_BRIDGE_1","mode":"read-only","source":"obd2","pids":[PIDS[p][0] for p in adapter.supported]})
            if self.path == "/v1/sample":
                try:
                    return self.response(200, {"schema":"SNK_BRIDGE_SAMPLE_1","source":"obd2","time":int(time.time()*1000),"values":adapter.sample()})
                except Exception:
                    return self.response(503, {"error":"Adapter unavailable; stop bridge and inspect connection"})
            self.response(404, {"error":"Unknown endpoint"})
        def do_POST(self):
            self.response(405, {"error":"Read-only"})
    return Handler

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--port", required=True, help="Local serial port (selected by owner)")
    parser.add_argument("--baud", type=int, choices=[9600,38400,115200], default=38400)
    args = parser.parse_args()
    if input("Authorized vehicle stationary in a safe place? Type YES: ").strip() != "YES":
        return
    import serial
    with serial.Serial(args.port, args.baud, timeout=.15, write_timeout=2) as port:
        adapter = Adapter(port)
        adapter.initialize()
        token = secrets.token_urlsafe(32)
        with HTTPServer((HOST, PORT), make_handler(adapter, token)) as server:
            print("SNK Bridge local only. Pairing token (keep private):", token, flush=True)
            print("Open SNK Garage, paste token, connect. Ctrl+C stops bridge.", flush=True)
            try:
                server.serve_forever()
            except KeyboardInterrupt:
                pass

if __name__ == "__main__":
    main()
