"""Live company simulation.

The company keeps working on its own: leads arrive, agents hand tasks to each
other, stock moves, support tickets open and close, and KPIs change. The data
is realistic demo data, clearly labelled in the UI, so the screen feels alive
without pretending that real customers are connected.
"""
from __future__ import annotations

import random
import threading
from datetime import datetime, timedelta

CUSTOMERS = [
    ("Noor Textiles", "Lahore"), ("Ravi Foods", "Sheikhupura"), ("Chenab Pharma", "Karachi"),
    ("Indus Cement", "Nowshera"), ("Sialkot Surgical", "Sialkot"), ("Multan Agro", "Multan"),
    ("Faisalabad Dyeing", "Faisalabad"), ("Gujranwala Steel", "Gujranwala"),
    ("Hyderabad Sugar", "Hyderabad"), ("Rawalpindi Motors", "Rawalpindi"),
]
PRODUCTS = ["Smart Vibration Sensor X2", "Energy Monitoring Meter E7", "PLC Control Panel Pro"]
TASKS = {
    "manager": ["Reviewing department reports", "Approving today's priorities", "Checking campaign results"],
    "sales": ["Calling a qualified lead", "Scoring new enquiries", "Preparing a quotation"],
    "inventory": ["Counting warehouse stock", "Checking supplier delivery", "Reserving units for an order"],
    "production": ["Scheduling installations", "Assigning engineers", "Checking site readiness"],
    "marketing": ["Drafting a customer announcement", "Segmenting opted-in customers", "Reviewing campaign replies"],
    "support": ["Answering a customer question", "Escalating a complaint to a human", "Closing a resolved ticket"],
    "cms": ["Updating a product page draft", "Checking website health", "Preparing a case study"],
}
ROOMS = {"manager": "boardroom", "sales": "sales", "inventory": "inventory", "production": "production",
         "marketing": "marketing", "support": "support", "cms": "cms"}


class LiveCompany:
    def __init__(self, seed: int = 7):
        self.lock = threading.Lock()
        self.reset(seed)

    def reset(self, seed: int = 7):
        with self.lock:
            self.rng = random.Random(seed)
            self.tick_count = 0
            self.clock = datetime.now().replace(hour=9, minute=0, second=0, microsecond=0)
            self.kpis = {"leads_today": 18, "orders_today": 4, "revenue_today": 740000,
                         "open_tickets": 6, "stock_units": 156, "website_visitors": 412}
            self.agents = {aid: {"id": aid, "room": ROOMS[aid], "task": TASKS[aid][0],
                                 "progress": self.rng.randint(15, 70), "status": "working",
                                  "tasks_completed": self.rng.randint(6, 24), "response_min": self.rng.randint(2, 14)}
                           for aid in TASKS}
            self.feed = []
            self.orders = []
            self.tickets = []
            self._event("manager", "boardroom", "Good morning. All departments are online. Today's target: 30 qualified leads.")
            self._event("sales", "sales", "Three new enquiries arrived from textile mills in Lahore.")
            self._event("inventory", "inventory", "Warehouse check complete. Sensor X2 stock is healthy for this week's orders.")
            return self.state()

    def _time(self):
        return self.clock.strftime("%I:%M %p")

    def _event(self, agent, room, message, kind="update"):
        self.feed.insert(0, {"time": self._time(), "agent": agent, "room": room,
                             "message": message, "kind": kind})
        self.feed = self.feed[:30]

    def state(self):
        return {"clock": self._time(), "tick": self.tick_count, "kpis": dict(self.kpis),
                "agents": [dict(a) for a in self.agents.values()],
                "feed": list(self.feed[:14]), "orders": list(self.orders[:6]),
                "tickets": list(self.tickets[:6]), "demo_data": True}

    def tick(self):
        with self.lock:
            self.tick_count += 1
            self.clock += timedelta(minutes=self.rng.choice([7, 11, 14, 18]))
            rng = self.rng
            # Every agent progresses; finished work becomes a new task, sometimes in another room.
            for aid, agent in self.agents.items():
                agent["progress"] = min(100, agent["progress"] + rng.randint(9, 26))
                if agent["progress"] >= 100:
                    agent["progress"] = rng.randint(4, 18)
                    agent["tasks_completed"] += 1
                    agent["response_min"] = max(1, agent["response_min"] + rng.choice([-1, 0, 0, 1]))
                    agent["task"] = rng.choice(TASKS[aid])
                    agent["room"] = rng.choice([ROOMS[aid], ROOMS[aid], "boardroom"])
            self.kpis["website_visitors"] += rng.randint(3, 19)
            roll = rng.random()
            customer, city = rng.choice(CUSTOMERS)
            product = rng.choice(PRODUCTS)
            if roll < 0.30:
                self.kpis["leads_today"] += rng.randint(1, 3)
                self.agents["sales"]["room"] = "sales"
                self._event("sales", "sales",
                            f"New enquiry from {customer}, {city}. They asked about {product}. Lead scored {rng.randint(68, 96)}/100.", "lead")
            elif roll < 0.50:
                qty = rng.randint(1, 6)
                value = qty * rng.choice([92000, 185000, 640000])
                self.kpis["orders_today"] += 1
                self.kpis["revenue_today"] += value
                self.kpis["stock_units"] = max(0, self.kpis["stock_units"] - qty)
                self.orders.insert(0, {"customer": customer, "city": city, "product": product,
                                       "qty": qty, "value": value, "status": "Reserved", "time": self._time()})
                self.agents["inventory"]["room"] = "inventory"
                self.agents["production"]["room"] = "boardroom"
                self._event("inventory", "inventory",
                            f"Order confirmed: {qty} x {product} for {customer}. Stock reserved and Production notified.", "order")
            elif roll < 0.68:
                self.kpis["open_tickets"] += 1
                issue = rng.choice(["Installation date confirmation", "Sensor reading question",
                                    "Quotation follow-up", "Warranty document request"])
                self.tickets.insert(0, {"customer": customer, "issue": issue, "status": "With Support Agent",
                                        "time": self._time()})
                self.agents["support"]["room"] = "support"
                self._event("support", "support",
                            f"{customer} opened a ticket: {issue}. I replied and kept a human handover ready.", "ticket")
            elif roll < 0.82 and self.kpis["open_tickets"] > 0:
                self.kpis["open_tickets"] -= 1
                if self.tickets:
                    self.tickets[0]["status"] = "Resolved"
                self._event("support", "support", "A support ticket was resolved and the customer confirmed satisfaction.", "ticket")
            elif roll < 0.92:
                self.agents["marketing"]["room"] = "boardroom"
                self._event("marketing", "boardroom",
                            "Campaign replies are coming in. I am separating hot leads from general questions for Sales.", "campaign")
            else:
                self.agents["cms"]["room"] = "cms"
                self._event("cms", "cms",
                            f"Website visitors crossed {self.kpis['website_visitors']} today. Product page draft is ready for approval.", "website")
            if self.tick_count % 6 == 0:
                self._event("manager", "boardroom",
                            f"Status check: {self.kpis['leads_today']} leads, {self.kpis['orders_today']} orders, "
                            f"{self.kpis['open_tickets']} open tickets. Keep going.", "manager")
            return self.state()


LIVE = LiveCompany()
