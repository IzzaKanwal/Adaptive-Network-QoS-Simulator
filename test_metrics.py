import unittest
from simulator.metrics import calculate_metrics


class TestMetrics(unittest.TestCase):
    def setUp(self):
        self.rows = [
            {"time": 0, "flow_id": "F1", "state": "Active",
             "demand": 10, "allocated": 5},
            {"time": 0, "flow_id": "F2", "state": "Active",
             "demand": 10, "allocated": 5},
            {"time": 1, "flow_id": "F1", "state": "Active",
             "demand": 10, "allocated": 10},
            {"time": 1, "flow_id": "F2", "state": "Finished",
             "demand": 10, "allocated": 0},
        ]

    def test_summary_metrics(self):
        result = calculate_metrics(self.rows, 20)
        summary = result["summary"]
        self.assertAlmostEqual(summary["average_throughput_mbps"], 10.0)
        self.assertAlmostEqual(summary["average_utilization_percent"], 50.0)
        self.assertAlmostEqual(summary["total_data_delivered_mbit"], 20.0)
        self.assertAlmostEqual(summary["average_jain_fairness"], 1.0)

    def test_finished_flow_excluded_from_active_demand(self):
        result = calculate_metrics(self.rows, 20)
        f2 = [x for x in result["flows"] if x["flow_id"] == "F2"][0]
        self.assertEqual(f2["active_seconds"], 1)
        self.assertAlmostEqual(f2["demand_satisfaction_percent"], 50.0)

    def test_invalid_capacity(self):
        with self.assertRaises(ValueError):
            calculate_metrics(self.rows, 0)

    def test_empty_results(self):
        result = calculate_metrics([], 20)
        self.assertEqual(result["summary"]["duration_seconds"], 0)
        self.assertEqual(result["timeline"], [])


if __name__ == "__main__":
    unittest.main()
