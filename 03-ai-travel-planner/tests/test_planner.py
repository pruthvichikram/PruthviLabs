import unittest
from planner import build_itinerary
class PlannerTests(unittest.TestCase):
    def test_schedule_created(self):
        trip = build_itinerary("nagpur", 2, ["nature"])
        self.assertEqual(trip.days, 2)
        self.assertTrue(trip.schedule)
    def test_unknown_destination(self):
        with self.assertRaises(ValueError):
            build_itinerary("mars", 2, [])
    def test_invalid_days(self):
        with self.assertRaises(ValueError):
            build_itinerary("goa", 0, [])
if __name__ == "__main__":
    unittest.main()
