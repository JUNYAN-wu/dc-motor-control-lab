import unittest
from motorlab.model import Controller, simulate, metrics


class MotorTests(unittest.TestCase):
    def test_voltage_limit(self):
        rows = simulate()
        self.assertTrue(all(abs(r[4]) <= 24 for r in rows))

    def test_tracking(self):
        result = metrics(simulate())
        self.assertLess(abs(result["final_error_rad_s"]), 0.1)
        self.assertIsNotNone(result["settling_2pct_s"])

    def test_load_step(self):
        rows = simulate(load=0.3)
        self.assertEqual(rows[0][5], 0)
        self.assertEqual(rows[-1][5], 0.3)
        self.assertLess(abs(metrics(rows)["final_error_rad_s"]), 0.5)

    def test_invalid_step(self):
        with self.assertRaises(ValueError):
            simulate(dt=0)

    def test_saturation(self):
        rows = simulate(controller=Controller(voltage_limit=1))
        self.assertTrue(all(abs(r[4]) <= 1 for r in rows))


if __name__ == "__main__":
    unittest.main()
