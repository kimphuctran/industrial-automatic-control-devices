import unittest
from decimal import Decimal
from extension.sensor_to_cpu import Frame, at_snapshot, decode_temperature, encode_temperature


class TemperatureChannelTests(unittest.TestCase):
    def test_endpoints_and_half_count(self):
        for value, word in [("0", "3333"), ("62.5", "b333"), ("100", "ffff")]:
            raw = encode_temperature(Decimal(value))
            self.assertEqual(raw.hex(), word)
            self.assertAlmostEqual(decode_temperature(raw), float(value), delta=.001)

    def test_availability_and_acquisition_age(self):
        f = Frame(bytes.fromhex("b333"), 12, 21)
        self.assertIsNone(at_snapshot([f], 20, 9))
        self.assertIsNotNone(at_snapshot([f], 21, 9))
        self.assertIsNone(at_snapshot([f], 30, 9))

    def test_bad_status_does_not_resurrect_old_value(self):
        old = Frame(bytes.fromhex("b333"), 10, 12)
        bad = Frame(bytes.fromhex("b333"), 13, 14, False)
        self.assertIsNone(at_snapshot([bad, old], 15, 9))

    def test_word_interpretation(self):
        b = bytes.fromhex("b333")
        self.assertEqual(int.from_bytes(b, "little"), 13235)
        self.assertEqual(int.from_bytes(b, "big", signed=True), -19661)
        with self.assertRaises(ValueError):
            decode_temperature(b[:1])
