import unittest

from simulator.models import NetworkFlow
from simulator.policies import (
    equal_share,
    priority_based,
    weighted_fair_sharing,
)


def make_flow(flow_id, demand, priority=1, weight=1):
    return NetworkFlow(
        flow_id=flow_id,
        application="Test",
        demand=demand,
        priority=priority,
        weight=weight,
        arrival_time=0,
        duration=10,
    )


class TestAllocationPolicies(unittest.TestCase):

    def check_valid(self, allocations, flows, capacity):
        self.assertLessEqual(sum(allocations.values()), capacity + 1e-9)

        for flow in flows:
            self.assertGreaterEqual(allocations[flow.flow_id], 0)
            self.assertLessEqual(
                allocations[flow.flow_id], flow.demand + 1e-9
            )

    def test_equal_share(self):
        flows = [
            make_flow("F1", 100),
            make_flow("F2", 100),
            make_flow("F3", 100),
        ]

        result = equal_share(90, flows)

        self.assertEqual(result, {
            "F1": 30.0,
            "F2": 30.0,
            "F3": 30.0,
        })

        self.check_valid(result, flows, 90)

    def test_equal_share_redistribution(self):
        flows = [
            make_flow("F1", 10),
            make_flow("F2", 100),
            make_flow("F3", 100),
        ]

        result = equal_share(90, flows)

        self.assertAlmostEqual(result["F1"], 10)
        self.assertAlmostEqual(result["F2"], 40)
        self.assertAlmostEqual(result["F3"], 40)

    def test_priority_based(self):
        flows = [
            make_flow("F1", 50, priority=1),
            make_flow("F2", 50, priority=3),
            make_flow("F3", 50, priority=2),
        ]

        result = priority_based(70, flows)

        self.assertEqual(result["F2"], 50)
        self.assertEqual(result["F3"], 20)
        self.assertEqual(result["F1"], 0)

        self.check_valid(result, flows, 70)

    def test_priority_tie_break(self):
        flows = [
            make_flow("F2", 50, priority=3),
            make_flow("F1", 50, priority=3),
        ]

        result = priority_based(50, flows)

        self.assertEqual(result["F1"], 50)
        self.assertEqual(result["F2"], 0)

    def test_weighted_fair_sharing(self):
        flows = [
            make_flow("F1", 100, weight=1),
            make_flow("F2", 100, weight=2),
            make_flow("F3", 100, weight=3),
        ]

        result = weighted_fair_sharing(60, flows)

        self.assertAlmostEqual(result["F1"], 10)
        self.assertAlmostEqual(result["F2"], 20)
        self.assertAlmostEqual(result["F3"], 30)

        self.check_valid(result, flows, 60)

    def test_weighted_redistribution(self):
        flows = [
            make_flow("F1", 5, weight=1),
            make_flow("F2", 100, weight=2),
            make_flow("F3", 100, weight=3),
        ]

        result = weighted_fair_sharing(60, flows)

        self.assertAlmostEqual(result["F1"], 5)
        self.assertAlmostEqual(result["F2"], 22)
        self.assertAlmostEqual(result["F3"], 33)

    def test_capacity_exceeds_demand(self):
        flows = [
            make_flow("F1", 10),
            make_flow("F2", 20),
        ]

        for policy in (equal_share, priority_based, weighted_fair_sharing):
            result = policy(100, flows)
            self.assertAlmostEqual(sum(result.values()), 30)

    def test_exact_capacity(self):
        flows = [
            make_flow("F1", 30),
            make_flow("F2", 20),
        ]

        for policy in (equal_share, priority_based, weighted_fair_sharing):
            result = policy(50, flows)
            self.assertAlmostEqual(sum(result.values()), 50)

    def test_empty_flows(self):
        for policy in (equal_share, priority_based, weighted_fair_sharing):
            self.assertEqual(policy(100, []), {})

    def test_single_flow(self):
        flows = [make_flow("F1", 100)]

        for policy in (equal_share, priority_based, weighted_fair_sharing):
            result = policy(40, flows)
            self.assertEqual(result["F1"], 40)

    def test_zero_capacity(self):
        flows = [make_flow("F1", 100)]

        for policy in (equal_share, priority_based, weighted_fair_sharing):
            result = policy(0, flows)
            self.assertEqual(result["F1"], 0)

    def test_invalid_capacity(self):
        flows = [make_flow("F1", 100)]

        for policy in (equal_share, priority_based, weighted_fair_sharing):
            with self.assertRaises(ValueError):
                policy(-10, flows)


if __name__ == "__main__":
    unittest.main()
