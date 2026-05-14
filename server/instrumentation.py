import json
import time
from pathlib import Path
class TurnTimer:
    def __init__(self):
        self.events = []
        self.t0 = None
    def mark(self, event: str):
        now = time.perf_counter()
        if self.t0 is None:
            self.t0 = now
        self.events.append({
            "event": event,
            "elapsed_ms": round((now - self.t0) * 1000, 2),
        })
    def report(self):
        deltas = {}
        for i in range(1, len(self.events)):
            prev_event = self.events[i - 1]
            curr_event = self.events[i]
            key = f"{prev_event['event']} -> {curr_event['event']}"
            deltas[key] = round(curr_event["elapsed_ms"] - prev_event["elapsed_ms"], 2)
        return {
            "events": self.events,
            "deltas": deltas,
            "total_ms": self.events[-1]["elapsed_ms"] if self.events else 0,
        }
    def persist(self, path: str):
        Path(path).parent.mkdir(parents=True, exist_ok=True)
        Path(path).write_text(json.dumps(self.report(), indent=2))
