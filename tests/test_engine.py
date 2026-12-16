import unittest

from app.engine import agent_cards, approve_mission, call_tool, forecast, run_mission


class LivingTwinTests(unittest.TestCase):
    def test_agent_cards_cover_all_departments(self):
        names = [c["name"] for c in agent_cards()]
        self.assertEqual(len(names), 7)
        self.assertIn("Manager Agent", names)
        self.assertIn("CMS Agent", names)

    def test_mission_waits_for_approval_and_sends_nothing(self):
        mission = run_mission("Launch our Smart Vibration Sensor X2 for textile customers in Lahore", 300000)
        self.assertEqual(mission["status"], "waiting_for_approval")
        self.assertFalse(mission["draft"]["sent"])
        self.assertGreater(mission["metrics"]["expected_leads"], 0)
        self.assertTrue(any(e["type"] == "PLAN_READY" for e in mission["events"]))

    def test_chaos_stock_zero_replans_to_preorders(self):
        mission = run_mission("Launch sensor for textile Lahore", 300000, chaos="stock")
        self.assertEqual(mission["stock"], 0)
        self.assertTrue(any(e["type"] == "CRISIS" for e in mission["events"]))

    def test_approval_is_dry_run_only(self):
        mission = run_mission("Launch energy meter for food processing Punjab", 500000)
        result = approve_mission(mission)
        self.assertEqual(result["sent"], 0)
        self.assertGreater(result["queued"], 0)

    def test_mcp_tools_and_forecast(self):
        self.assertTrue(call_tool("customers.search_segment", {"query": "textile Lahore"})["opted_in_only"])
        self.assertFalse(call_tool("announcement.draft")["sent"])
        rows = forecast(30, 300000)
        self.assertEqual(len(rows), 31)
        self.assertGreater(rows[-1]["leads"], rows[0]["leads"])


if __name__ == "__main__":
    unittest.main()


class LiveCompanyTests(unittest.TestCase):
    def test_company_keeps_working_on_its_own(self):
        from app.simulation import LiveCompany
        company = LiveCompany(seed=3)
        start = company.state()
        for _ in range(12):
            state = company.tick()
        self.assertEqual(state["tick"], 12)
        self.assertGreater(state["kpis"]["website_visitors"], start["kpis"]["website_visitors"])
        self.assertGreater(len(state["feed"]), 3)
        self.assertTrue(all(0 <= a["progress"] <= 100 for a in state["agents"]))

    def test_live_data_is_labelled_demo(self):
        from app.simulation import LiveCompany
        self.assertTrue(LiveCompany().state()["demo_data"])
