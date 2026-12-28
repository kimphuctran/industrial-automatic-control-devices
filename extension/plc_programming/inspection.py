"""One PLC scan of the package inspection station. Mass is measured in grams."""

DISABLED, WAIT_CLEAR, ARMED = range(3)
NO_EVENT, ACCEPT, REVIEW = range(3)


class Inspector:
    def __init__(self):
        self.state = DISABLED

    def scan(self, run: bool, present: bool, quality_ok: bool, mass_g: int):
        """Return (state after this scan, one-scan inspection event)."""
        event = NO_EVENT
        if not run:
            self.state = DISABLED
        elif self.state == DISABLED:
            self.state = WAIT_CLEAR
        elif not present:
            self.state = ARMED
        elif self.state == ARMED:
            self.state = WAIT_CLEAR
            event = ACCEPT if quality_ok and 990 <= mass_g <= 1010 else REVIEW
        return self.state, event
