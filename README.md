# Corpovia — A Company in Motion

Corpovia is a live multi-agent company simulation built by **Alam Sher**, AI Engineer working in Agentic AI and Generative AI.

One manager agent coordinates six department agents — Sales, Inventory, Production, Marketing, Support and CMS — through live leads, orders, support tickets, KPIs and announcement drafts with human approval.

![Corpovia live dashboard](screenshots/corpovia-dashboard.png)

## Screenshots

| Launch Mission | Live Company | Approval & Results |
|---|---|---|
| ![Mission](screenshots/corpovia-1-mission.png) | ![Live](screenshots/corpovia-2-live.png) | ![Approval](screenshots/corpovia-3-approval.png) |

## What it shows

- **Launch Mission** — one goal, delegated by the manager agent to departments
- **Live Company simulation** — automatic leads, orders, tickets, agent tasks and KPI updates
- **Department Performance panel** — current work, progress and response time per department
- **Chaos Mode and Future Slider** — stress-test and preview the company
- **Announcement draft with human approval** — nothing sends without a person approving it

## Architecture (honest note)

The agents coordinate in one orchestrated Python system using local reference-pattern implementations inspired by modern agent protocols:

- A2A-style agent cards and delegation
- MCP-style internal tool registry
- AG-UI-style live event streaming to the screen
- A2UI-style JSON mission surfaces
- Per-department Agent Skills (`SKILL.md`) files

This is a working prototype on demo data. It is not an official SDK/spec-certified set of separate agent servers, and no real messages are sent.

## Run it

Python 3 standard library only — no installs needed.

```bash
python3 server.py
```

Then open http://127.0.0.1:8790 in your browser.

## Tests

```bash
python3 -m pytest tests/ -q
```

## Author

Alam Sher — AI Engineer | Agentic AI, GenAI & RAG | AI Agents, LLM Apps & Automation
