import unittest

from bus_stop_reader.parser import format_for_speech, parse_arrivals


class ParserTests(unittest.TestCase):
    def test_parses_simple_rows(self) -> None:
        arrivals = parse_arrivals("4A City Centre 3 mins\n8B Malone 12 mins\nG1 West Belfast due")
        self.assertEqual(len(arrivals), 3)
        self.assertEqual(arrivals[0].route, "4A")
        self.assertEqual(arrivals[0].destination, "City Centre")
        self.assertEqual(arrivals[0].due, "3 min")
        self.assertEqual(arrivals[2].route, "G1")
        self.assertEqual(arrivals[2].due, "due")

    def test_parses_wrapped_rows(self) -> None:
        arrivals = parse_arrivals("4A\nCity Centre\n3 mins\n8B\nMalone\nnow")
        self.assertEqual(len(arrivals), 2)
        self.assertEqual(arrivals[0].destination, "City Centre")
        self.assertEqual(arrivals[1].due, "now")

    def test_speech_fallback(self) -> None:
        self.assertIn("could not read", format_for_speech([]))

    def test_speech_limits_rows(self) -> None:
        arrivals = parse_arrivals(
            "\n".join(
                [
                    "1A Place One 1 min",
                    "2A Place Two 2 mins",
                    "3A Place Three 3 mins",
                    "4A Place Four 4 mins",
                    "5A Place Five 5 mins",
                    "6A Place Six 6 mins",
                ]
            )
        )
        spoken = format_for_speech(arrivals)
        self.assertIn("Route 5A", spoken)
        self.assertNotIn("Route 6A", spoken)


if __name__ == "__main__":
    unittest.main()
