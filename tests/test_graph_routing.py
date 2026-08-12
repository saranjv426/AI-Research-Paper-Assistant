import unittest

from research_assistant.routing import route_after_retrieve_mode


class GraphRoutingTest(unittest.TestCase):
    def test_route_after_retrieve_maps_modes_to_nodes(self):
        self.assertEqual(route_after_retrieve_mode("ask"), "answer")
        self.assertEqual(route_after_retrieve_mode("summarize"), "summarize")
        self.assertEqual(route_after_retrieve_mode("compare"), "compare")
        self.assertEqual(route_after_retrieve_mode("gaps"), "gaps")


if __name__ == "__main__":
    unittest.main()
