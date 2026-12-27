from concurrent.futures import ThreadPoolExecutor
import unittest
import importlib.util

from simulation import allocate_votes, FINAL_COUNTS, FINAL_TOTAL_VOTES, Simulation


class Clock:
    def __init__(self):
        self.elapsed = 0
        self.wall = 1_000

    def monotonic(self):
        return self.elapsed

    def wall_clock(self):
        return self.wall


class SimulationTests(unittest.TestCase):
    def setUp(self):
        self.clock = Clock()
        self.sim = Simulation(self.clock.monotonic, self.clock.wall_clock)

    def test_all_allocation_steps(self):
        previous = (0, 0, 0, 0)
        for counted in range(FINAL_TOTAL_VOTES + 1):
            counts = allocate_votes(counted)
            self.assertEqual(sum(counts), counted)
            self.assertTrue(all(old <= new <= final
                                for old, new, final in zip(previous, counts, FINAL_COUNTS)))
            previous = counts
        self.assertEqual(previous, FINAL_COUNTS)

    def test_out_of_range(self):
        for counted in (-1, FINAL_TOTAL_VOTES + 1):
            with self.assertRaises(ValueError):
                allocate_votes(counted)

    def test_requests_cannot_accelerate_count(self):
        self.clock.elapsed = 60
        initial = self.sim.snapshot()
        with ThreadPoolExecutor(max_workers=8) as pool:
            results = list(pool.map(lambda _: self.sim.snapshot(), range(500)))
        self.assertTrue(all(p["totalVotes"] == initial["totalVotes"] for p in results))
        self.assertEqual(sorted(p["requestNumber"] for p in results), list(range(2, 502)))

    def test_wall_clock_change_does_not_affect_progress(self):
        self.clock.elapsed = 150
        before = self.sim.snapshot()
        self.clock.wall -= 500
        after = self.sim.snapshot()
        self.assertEqual(before["totalVotes"], FINAL_TOTAL_VOTES // 2)
        self.assertEqual(before["totalVotes"], after["totalVotes"])
        self.assertEqual(after["lastUpdated"], 500)

    def test_start_and_finish(self):
        initial = self.sim.snapshot()
        self.assertEqual(initial["totalVotes"], 0)
        self.assertTrue(initial["simulation"])
        self.clock.elapsed = 301
        final = self.sim.snapshot()
        self.assertEqual(final["countedPercentage"], 100)
        self.assertEqual(final["totalVotes"], FINAL_TOTAL_VOTES)
        self.assertEqual(tuple(c["votes"] for c in final["candidates"])
                         + (final["blankVotes"], final["nullVotes"]), FINAL_COUNTS)
        self.assertIn("DADOS FICTÍCIOS", final["notice"])


@unittest.skipUnless(importlib.util.find_spec("flask"), "Flask is not installed")
class HttpTests(unittest.TestCase):
    def test_json_and_headers(self):
        from app import app

        with app.test_client() as client:
            for path in ("/", "/results"):
                response = client.get(path)
                self.assertEqual(response.status_code, 200)
                self.assertTrue(response.get_json()["simulation"])
                self.assertIn("no-store", response.headers["Cache-Control"])
                self.assertEqual(response.headers["X-Content-Type-Options"], "nosniff")
                self.assertEqual(response.headers["X-Simulation"], "fictional-test-data")
            self.assertIn("DADOS FICTÍCIOS", client.get("/results").get_json()["notice"])


if __name__ == "__main__":
    unittest.main()
