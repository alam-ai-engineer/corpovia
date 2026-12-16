# Corpovia

Corpovia is a multi agent company simulation prototype built by Alam Sher.

One manager agent coordinates six department agents for sales, inventory, production, marketing, support and finance. The simulation uses demo leads, orders, support tickets and KPI updates. Announcement drafts require human approval before anything is sent.

![Corpovia dashboard](screenshots/corpovia-dashboard.png)

## Screenshots

| Launch Mission | Company Simulation | Approval and Results |
|---|---|---|
| ![Mission](screenshots/corpovia-1-mission.png) | ![Simulation](screenshots/corpovia-2-live.png) | ![Approval](screenshots/corpovia-3-approval.png) |

## What it shows

**Launch Mission.** One goal is delegated by the manager agent to the relevant departments.

**Company simulation.** Demo leads, orders, tickets, agent tasks and KPI updates move through the system.

**Department performance.** Each department shows its current work, progress and response time.

**Chaos Mode and Future Slider.** Controls for stress testing the simulation and previewing possible outcomes.

**Human approval.** Announcement drafts are reviewed by a person before sending.

## Architecture

The agents coordinate inside one orchestrated Python system. The implementation follows reference patterns for agent delegation, an internal tool registry, event streaming to the screen, JSON mission surfaces and per department skill files.

This is a working prototype on demo data. It is not a set of separate production services and it is not certified against an official agent protocol specification.

## Author

Alam Sher, AI Engineer. [GitHub](https://github.com/alam-ai-engineer) · [Fiverr](https://www.fiverr.com/alamsher6252)
