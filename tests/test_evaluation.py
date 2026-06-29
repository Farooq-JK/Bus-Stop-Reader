import unittest

from bus_stop_reader.evaluation import summarize


class EvaluationTests(unittest.TestCase):
    def test_empty_summary(self) -> None:
        summary = summarize([])
        self.assertEqual(summary["images"], 0)
        self.assertIsNone(summary["route_accuracy"])


if __name__ == "__main__":
    unittest.main()
