from dataclasses import dataclass, field

WINDOW = 60.0  # seconds the rate is taken over


@dataclass
class Pace:
    """How fast a run goes, from the messages ended at each job's end: the rate over the last
    minute, and the time left at that rate. Times are the run's clock's, in seconds; nothing
    here reads a clock."""

    start: float
    samples: list[tuple[float, int]] = field(default_factory=list)  # (when, messages ended)

    def record(self, at: float, ended: int) -> None:
        self.samples.append((at, ended))

    @property
    def ended(self) -> int:
        return self.samples[-1][1] if self.samples else 0

    def rate(self, now: float) -> float:
        """Messages a minute over the last minute, all the run before a minute has gone; a
        stall lowers it as the time goes."""
        base = (self.start, 0)
        for sample in self.samples:
            if sample[0] <= now - WINDOW:
                base = sample
        seconds = now - base[0]
        return (self.ended - base[1]) * 60 / seconds if seconds > 0 else 0.0

    def left(self, total: int, now: float) -> float | None:
        """The seconds left to reach `total` at the current rate; None before a job has ended
        or while nothing moves."""
        rate = self.rate(now)
        if not self.samples or rate <= 0:
            return None
        return max(total - self.ended, 0) * 60 / rate
