"""Reproduce the Chapter 2/5 temperature channel and its task snapshots."""
from dataclasses import dataclass
from decimal import Decimal, ROUND_HALF_UP
from typing import Optional, Sequence


@dataclass(frozen=True)
class Frame:
    word: bytes
    acquired_ms: int
    received_ms: int
    good: bool = True


def encode_temperature(celsius: Decimal) -> bytes:
    """Teaching transmitter, 0–100 °C; 4–20 mA and a 250-ohm shunt."""
    if not Decimal(0) <= celsius <= Decimal(100):
        raise ValueError("Temperature outside calibrated span")
    current_ma = Decimal(4) + Decimal(16) * celsius / 100
    volts = current_ma / 4
    code = (volts * 65535 / 5).quantize(Decimal(1), rounding=ROUND_HALF_UP)
    return int(code).to_bytes(2, "big")


def decode_temperature(word: bytes) -> float:
    if len(word) != 2:
        raise ValueError("Expected exactly two bytes")
    return 125 * int.from_bytes(word, "big") / 65535 - 25


def at_snapshot(records: Sequence[Frame], now_ms: int,
                max_age_ms: int) -> Optional[float]:
    """One channel on one clock. The most recent acquisition owns its status."""
    if max_age_ms < 0:
        raise ValueError("Negative age limit")
    if any(f.acquired_ms > f.received_ms for f in records):
        raise ValueError("Arrival precedes acquisition")
    eligible = [f for f in records if f.received_ms <= now_ms]
    if not eligible:
        return None
    latest = max(eligible, key=lambda f: (f.acquired_ms, f.received_ms))
    if not latest.good or now_ms - latest.acquired_ms > max_age_ms:
        return None
    return decode_temperature(latest.word)


if __name__ == "__main__":
    word = encode_temperature(Decimal("62.5"))
    print(f"Frame {word.hex(' ').upper()} = {decode_temperature(word):.3f} °C")
    for arrival in (16, 21):
        for release in (10, 20, 30):
            value = at_snapshot([Frame(word, 12, arrival)], release, 9)
            reading = "unavailable or stale" if value is None else f"{value:.3f} °C"
            print(f"Arrival {arrival} ms, task {release} ms: {reading}")
