#!/usr/bin/env python3
"""Corpovia server. Python standard library only.

Run:  python3 server.py
Open: http://127.0.0.1:8790
"""
from __future__ import annotations

import json
import mimetypes
import time
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import parse_qs, urlparse

from app.engine import AGENTS, COMPANY, TOOLS, agent_cards, approve_mission, call_tool, forecast, run_mission
from app.page import PAGE
from app.simulation import LIVE

ROOT = Path(__file__).resolve().parent
STATIC = ROOT / "static"
MISSIONS: dict[str, dict] = {}
PORT = 8790

STACK = [
    {"name": "Manager", "full": "Manager Agent", "job": "Breaks a business goal into tasks and coordinates every department.",
     "here": "Give Corpovia one goal and the Manager assigns Sales, Inventory, Production, Marketing, Support and CMS their work."},
    {"name": "Sales", "full": "Sales Agent", "job": "Finds the right customers and estimates demand.",
     "here": "Only opted-in customers are selected, and every lead is scored before Sales calls."},
    {"name": "Inventory", "full": "Inventory Agent", "job": "Checks stock and reserves units for confirmed orders.",
     "here": "If stock runs out, the launch automatically switches to pre-orders."},
    {"name": "Production", "full": "Production Agent", "job": "Schedules engineers, installations and delivery dates.",
     "here": "Every mission gets a realistic timeline with buffer days after a crisis."},
    {"name": "Marketing", "full": "Marketing Agent", "job": "Drafts email and WhatsApp announcements for the right audience.",
     "here": "Nothing is sent until a human approves the draft."},
    {"name": "Support", "full": "Support Agent", "job": "Answers customer questions and prepares human handover.",
     "here": "Pricing, complaints and site visits always go to a human."},
    {"name": "CMS", "full": "CMS Agent", "job": "Prepares website product pages and checks website health.",
     "here": "Pages stay as drafts until they are approved for publishing."},
]


class Handler(BaseHTTPRequestHandler):
    def log_message(self, *args):  # keep the terminal clean for recording
        pass

    def send_json(self, payload, status=200):
        body = json.dumps(payload).encode()
        self.send_response(status)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def read_json(self):
        length = int(self.headers.get("Content-Length") or 0)
        if not length:
            return {}
        try:
            return json.loads(self.rfile.read(length) or b"{}")
        except json.JSONDecodeError:
            return {}

    def do_GET(self):
        parsed = urlparse(self.path)
        path, query = parsed.path, parse_qs(parsed.query)
        if path == "/api/state":
            return self.send_json({"company": COMPANY, "agents": AGENTS, "tools": TOOLS, "stack": STACK})
        if path == "/api/agents" or path == "/.well-known/agent-card.json":
            cards = agent_cards()
            return self.send_json(cards[0] if path.startswith("/.well") else {"agents": cards})
        if path == "/api/mcp/tools":
            return self.send_json({"tools": TOOLS})
        if path == "/api/live":
            return self.send_json(LIVE.state())
        if path == "/api/forecast":
            days = int((query.get("days") or [30])[0])
            budget = int((query.get("budget") or [300000])[0])
            return self.send_json({"forecast": forecast(days, budget)})
        if path == "/api/mission/stream":
            return self.stream_mission((query.get("id") or [""])[0])
        if path == "/":
            body = PAGE.encode()
            self.send_response(200)
            self.send_header("Content-Type", "text/html; charset=utf-8")
            self.send_header("Content-Length", str(len(body)))
            self.send_header("Cache-Control", "no-store")
            self.end_headers()
            self.wfile.write(body)
            return
        target = (STATIC / path.lstrip("/")).resolve()
        if STATIC.resolve() not in target.parents or not target.is_file():
            return self.send_json({"error": "Not found"}, 404)
        body = target.read_bytes()
        self.send_response(200)
        self.send_header("Content-Type", mimetypes.guess_type(target.name)[0] or "text/plain")
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        self.wfile.write(body)

    def stream_mission(self, mission_id: str):
        mission = MISSIONS.get(mission_id)
        if not mission:
            return self.send_json({"error": "Mission not found"}, 404)
        self.send_response(200)
        self.send_header("Content-Type", "text/event-stream")
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        for event in mission["events"]:
            self.wfile.write(f"data: {json.dumps(event)}\n\n".encode())
            self.wfile.flush()
            time.sleep(0.85)
        self.wfile.write(b"data: {\"type\": \"STREAM_END\"}\n\n")
        self.wfile.flush()

    def do_POST(self):
        path = urlparse(self.path).path
        data = self.read_json()
        try:
            if path == "/api/mission":
                mission = run_mission(data.get("command", ""), data.get("budget_pkr", 300000), data.get("chaos", ""))
                MISSIONS[mission["id"]] = mission
                return self.send_json(mission)
            if path == "/api/approve":
                mission = MISSIONS.get(data.get("mission_id", ""))
                if not mission:
                    return self.send_json({"error": "Mission not found"}, 404)
                return self.send_json(approve_mission(mission))
            if path == "/api/live/tick":
                return self.send_json(LIVE.tick())
            if path == "/api/live/reset":
                return self.send_json(LIVE.reset())
            if path == "/api/mcp/call":
                return self.send_json({"result": call_tool(data.get("tool", ""), data.get("args", {}))})
        except ValueError as exc:
            return self.send_json({"error": str(exc)}, 400)
        return self.send_json({"error": "Not found"}, 404)


if __name__ == "__main__":
    print(f"Corpovia is running at http://127.0.0.1:{PORT}")
    print("Press Ctrl+C to stop.")
    ThreadingHTTPServer(("127.0.0.1", PORT), Handler).serve_forever()
