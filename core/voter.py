import time
from collections import Counter, defaultdict

class PlateVoter:
    def __init__(self, buffer_size, min_count, min_ratio, lock_timeout):
        self.buffer_size = buffer_size
        self.min_count = min_count
        self.min_ratio = min_ratio
        self.lock_timeout = lock_timeout
        self.regions = defaultdict(lambda: {
            "buffer": [],
            "locked": None,
            "last_seen": 0.0
        })

    def _key(self, x1, y1, x2, y2):
        cx = (x1 + x2) // 2 // 50
        cy = (y1 + y2) // 2 // 50
        return (cx, cy)

    def update(self, x1, y1, x2, y2, reading):
        key = self._key(x1, y1, x2, y2)
        data = self.regions[key]
        data["last_seen"] = time.time()

        if data["locked"]:
            return data["locked"]

        data["buffer"].append(reading)
        if len(data["buffer"]) > self.buffer_size:
            data["buffer"].pop(0)

        return self._vote(key)

    def _vote(self, key):
        data = self.regions[key]
        buf = data["buffer"]
        if not buf:
            return None
        counts = Counter(buf)
        winner, win_count = counts.most_common(1)[0]
        ratio = win_count / len(buf)
        if win_count >= self.min_count and ratio >= self.min_ratio:
            data["locked"] = winner
            return winner
        return None

    def cleanup(self):
        now = time.time()
        dead = [k for k, v in self.regions.items() if now - v["last_seen"] > self.lock_timeout]
        for k in dead:
            del self.regions[k]