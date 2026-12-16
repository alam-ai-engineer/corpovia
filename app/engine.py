"""Corpovia engine.

This is a local, deterministic reference implementation of the modern agent
protocol patterns: A2A-style agent cards and delegation, an MCP-style tool
registry, AG-UI-style streamed events and A2UI-style declarative surfaces.
It deliberately uses demo data and dry-run sending so it can be shown safely.
"""
from __future__ import annotations

import json
import math
import re
import uuid
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
COMPANY = json.loads((ROOT / "data" / "company.json").read_text(encoding="utf-8"))

AGENTS = [
    {"id": "manager", "name": "Manager Agent", "room": "boardroom", "color": "#f43f5e", "icon": "M",
     "role": "Breaks a business goal into tasks and delegates them.", "skill": "orchestration"},
    {"id": "sales", "name": "Sales Agent", "room": "sales", "color": "#38bdf8", "icon": "S",
     "role": "Finds the right customer segment and estimates demand.", "skill": "sales-agent"},
    {"id": "inventory", "name": "Inventory Agent", "room": "inventory", "color": "#f59e0b", "icon": "I",
     "role": "Checks stock, lead time and reorder risk.", "skill": "inventory-agent"},
    {"id": "production", "name": "Production Agent", "room": "production", "color": "#a78bfa", "icon": "P",
     "role": "Builds a realistic delivery and installation timeline.", "skill": "production-agent"},
    {"id": "marketing", "name": "Marketing Agent", "room": "marketing", "color": "#34d399", "icon": "K",
     "role": "Drafts the email and WhatsApp announcement for approval.", "skill": "marketing-agent"},
    {"id": "support", "name": "Support Agent", "room": "support", "color": "#fb7185", "icon": "H",
     "role": "Prepares answers and a human handover path.", "skill": "support-agent"},
    {"id": "cms", "name": "CMS Agent", "room": "cms", "color": "#22d3ee", "icon": "C",
     "role": "Prepares the website product page and publish checklist.", "skill": "cms-agent"},
]
AGENT_BY_ID = {a["id"]: a for a in AGENTS}

TOOLS = [
    {"name": "customers.search_segment", "description": "Find opted-in customers by industry and city."},
    {"name": "inventory.check_stock", "description": "Read stock and supplier lead time for a product."},
    {"name": "production.plan_timeline", "description": "Create a delivery and installation timeline."},
    {"name": "cms.prepare_page", "description": "Prepare a product page draft in the CMS."},
    {"name": "announcement.draft", "description": "Draft email and WhatsApp copy. Never sends by itself."},
    {"name": "support.prepare_faq", "description": "Prepare likely questions and handover rules."},
]

CHAOS = {
    "stock": {"title": "Stock dropped to zero", "agent": "inventory",
              "alert": "Warehouse stock just hit zero. I am switching the launch to pre-orders and reserving the next supplier batch."},
    "website": {"title": "Website went down", "agent": "cms",
                "alert": "The product page is unreachable. I am publishing a status banner and moving the campaign link to a backup landing page."},
    "customer": {"title": "A major customer is angry", "agent": "support",
                 "alert": "A key customer reported a delayed installation. I paused their marketing messages and created a human handover case."},
    "competitor": {"title": "A competitor launched first", "agent": "sales",
                   "alert": "A competitor launched a similar sensor today. I am sharpening our message around local support and faster installation."},
}


def agent_cards() -> list[dict]:
    """A2A-style discovery cards: who each agent is and what it can do."""
    return [{
        "name": a["name"], "description": a["role"],
        "url": f"/a2a/{a['id']}", "version": "1.0.0",
        "capabilities": {"streaming": True, "pushNotifications": False},
        "skills": [{"id": a["skill"], "name": a["skill"].replace("-", " ").title(),
                    "description": a["role"]}],
    } for a in AGENTS]


def call_tool(name: str, args: dict | None = None) -> dict:
    """MCP-style tool call. Tools read demo data or create drafts only."""
    args = args or {}
    if name == "customers.search_segment":
        seg = pick_segment(str(args.get("query", "")))
        return {"segment": seg, "opted_in_only": True}
    if name == "inventory.check_stock":
        return {"product": pick_product(str(args.get("query", "")))}
    if name == "production.plan_timeline":
        product = pick_product(str(args.get("query", "")))
        return {"timeline": timeline(product, crisis=False)}
    if name == "cms.prepare_page":
        product = pick_product(str(args.get("query", "")))
        return {"draft_page": f"/products/{product['id']}", "status": "draft", "published": False}
    if name == "announcement.draft":
        return {"status": "draft", "sent": False, "requires_human_approval": True}
    if name == "support.prepare_faq":
        return {"faq_count": 6, "human_handover": True}
    raise ValueError(f"Unknown tool: {name}")


def pick_product(text: str) -> dict:
    low = text.lower()
    for product in COMPANY["products"]:
        words = [w for w in re.split(r"[^a-z0-9]+", product["name"].lower()) if len(w) > 3]
        if any(w in low for w in words):
            return product
    if "energy" in low or "meter" in low:
        return COMPANY["products"][2]
    if "plc" in low or "panel" in low:
        return COMPANY["products"][1]
    return COMPANY["products"][0]


def pick_segment(text: str) -> dict:
    low = text.lower()
    for segment in COMPANY["segments"]:
        first = segment["name"].split(",")[0].split()[0].lower()
        city = segment["name"].split(",")[-1].strip().lower()
        if first in low or city in low:
            return segment
    return COMPANY["segments"][0]


def timeline(product: dict, crisis: bool) -> list[dict]:
    extra = 7 if crisis else 0
    return [
        {"day": 1, "task": "Approve campaign and product page"},
        {"day": 2, "task": "Send announcement to opted-in customers"},
        {"day": 4, "task": "Sales calls and site surveys"},
        {"day": product["lead_days"] + extra, "task": "First installations begin"},
        {"day": product["lead_days"] + extra + 10, "task": "Review leads, support tickets and reorder point"},
    ]


def forecast(days: int, budget_pkr: int = 300000, crisis: bool = False) -> list[dict]:
    days = max(1, min(int(days), 90))
    reach_factor = 0.55 + min(budget_pkr, 1000000) / 1000000 * 0.7
    crisis_factor = 0.72 if crisis else 1.0
    rows = []
    for day in range(days + 1):
        leads = round(74 * reach_factor * crisis_factor * (1 - math.exp(-day / 11)))
        orders = round(leads * 0.16)
        rows.append({"day": day, "leads": leads, "orders": orders,
                     "revenue_pkr": orders * COMPANY["products"][0]["price_pkr"]})
    return rows


def _event(kind: str, agent: str, room: str, message: str, surface: dict | None = None) -> dict:
    # AG-UI-style typed event. The browser renders it live as it streams in.
    return {"type": kind, "agent": agent, "room": room, "message": message,
            "surface": surface or {}}


def _surface(title: str, rows: list[dict], action: str = "") -> dict:
    # A2UI-style declarative surface: the agent describes the UI as data,
    # the trusted frontend renders it with its own components. No code ships.
    return {"createSurface": {"surfaceId": "mission-result", "title": title},
            "updateComponents": [{"type": "StatRow", **r} for r in rows],
            "action": action}


def run_mission(command: str, budget_pkr: int = 300000, chaos: str = "") -> dict:
    command = (command or "").strip() or "Launch our new product for textile customers in Lahore"
    budget_pkr = max(50000, min(int(budget_pkr or 300000), 2000000))
    product = pick_product(command)
    segment = pick_segment(command)
    crisis = CHAOS.get(chaos)
    stock = 0 if chaos == "stock" else product["stock"]
    audience = segment["opted_in"]
    if chaos == "customer":
        audience = max(audience - 1, 0)
    expected_leads = round(audience * segment["interest"] * (0.55 + min(budget_pkr, 1000000) / 1000000 * 0.7))
    if crisis:
        expected_leads = round(expected_leads * 0.78)
    expected_orders = max(round(expected_leads * 0.16), 1)
    plan_days = timeline(product, crisis=bool(crisis))

    events = [
        _event("MISSION_STARTED", "manager", "boardroom",
               f"Goal received. I will coordinate six specialist agents for: {command}"),
        _event("WORKING", "sales", "sales",
               f"I found {audience} opted-in customers in {segment['name']}. Nobody outside consent will be contacted."),
        _event("WORKING", "inventory", "inventory",
               (f"Stock check: {stock} units of {product['name']} are available. Lead time is {product['lead_days']} days."
                if stock else f"Stock check: {product['name']} is at zero. Pre-orders only, next batch in {product['lead_days'] + 7} days.")),
        _event("STEP", "production", "production",
               f"Timeline ready. First installations can begin on day {plan_days[3]['day']}."),
        _event("STEP", "cms", "cms",
               f"Product page draft prepared for {product['name']}. It stays unpublished until approval."),
        _event("STEP", "support", "support",
               "Six likely customer questions prepared, with human handover for pricing, complaints and site visits."),
        _event("STEP", "marketing", "marketing",
               "Email and WhatsApp drafts are ready. I will not send anything without human approval."),
    ]
    if crisis:
        events.append(_event("CRISIS", crisis["agent"], AGENT_BY_ID[crisis["agent"]]["room"],
                             f"{crisis['title']}. {crisis['alert']}"))
        events.append(_event("STEP", "manager", "boardroom",
                             "Plan revised after the crisis. The launch continues with the safer route and a smaller first audience."))
    surface = _surface("Mission plan", [
        {"label": "Product", "value": product["name"]},
        {"label": "Audience", "value": f"{audience} opted-in customers"},
        {"label": "Expected leads", "value": str(expected_leads)},
        {"label": "Expected orders", "value": str(expected_orders)},
        {"label": "Budget", "value": f"PKR {budget_pkr:,}"},
        {"label": "First installations", "value": f"Day {plan_days[3]['day']}"},
    ], action="approve_announcement")
    events.append(_event("PLAN_READY", "manager", "boardroom",
                         "Here is the complete plan. Approve it and the announcement will be queued for the selected customers.",
                         surface=surface))
    events.append(_event("MISSION_READY", "manager", "boardroom",
                         "Mission planned. Waiting for human approval. Nothing has been sent."))

    draft = {
        "subject": f"Introducing {product['name']} for {segment['name']}",
        "email": (f"Assalamualaikum, Industrad is introducing {product['name']}. "
                  f"Our local engineering team can survey your plant and plan installation within {plan_days[3]['day']} days. "
                  "Reply to this email to book a site visit."),
        "whatsapp": (f"Assalamualaikum, this is Industrad. {product['name']} is now available for {segment['name']}. "
                     "Reply YES and our team will arrange a site survey."),
        "audience": audience, "status": "waiting_for_approval", "sent": False,
    }
    return {
        "id": uuid.uuid4().hex[:10], "command": command, "budget_pkr": budget_pkr,
        "chaos": chaos, "product": product, "segment": segment, "stock": stock,
        "events": events, "draft": draft, "timeline": plan_days,
        "metrics": {"audience": audience, "expected_leads": expected_leads,
                    "expected_orders": expected_orders,
                    "expected_revenue_pkr": expected_orders * product["price_pkr"]},
        "forecast": forecast(30, budget_pkr, crisis=bool(crisis)),
        "status": "waiting_for_approval",
    }


def approve_mission(mission: dict) -> dict:
    """Human gate. Even after approval this prototype only queues a dry run."""
    mission["status"] = "approved_dry_run"
    mission["draft"]["status"] = "approved_dry_run"
    return {"status": "approved_dry_run", "queued": mission["draft"]["audience"],
            "sent": 0, "message": "Approved. Announcement queued."}
