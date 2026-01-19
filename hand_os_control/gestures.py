# gestures.py
import time
import math

# ---------------- BASIC GESTURES ----------------
def is_pinch(lm):
    return math.dist(
        (lm[4].x, lm[4].y),
        (lm[8].x, lm[8].y)
    ) < 0.035

def is_fist(lm):
    tips = [8, 12, 16, 20]
    pips = [6, 10, 14, 18]
    return all(lm[t].y > lm[p].y for t, p in zip(tips, pips))

def three_fingers_up(lm):
    return (
        lm[8].y < lm[6].y and
        lm[12].y < lm[10].y and
        lm[16].y < lm[14].y and
        lm[20].y > lm[18].y
    )

def two_fingers_up(lm):
    return (
        lm[8].y < lm[6].y and
        lm[12].y < lm[10].y and
        lm[16].y > lm[14].y and
        lm[20].y > lm[18].y
    )

# ---------------- SWIPE DETECTOR ----------------
class SwipeDetector:
    def __init__(self):
        self.start_x = None
        self.start_time = None
        self.COOLDOWN = 0.6
        self.HOLD_TIME = 0.25
        self.DISTANCE = 0.08
        self.last_swipe = 0

    def detect(self, lm):
        if not three_fingers_up(lm):
            self.start_x = None
            return None

        palm_x = (lm[0].x + lm[9].x) / 2
        now = time.time()

        if self.start_x is None:
            self.start_x = palm_x
            self.start_time = now
            return None

        dx = palm_x - self.start_x
        elapsed = now - self.start_time

        if elapsed >= self.HOLD_TIME and abs(dx) > self.DISTANCE:
            if now - self.last_swipe > self.COOLDOWN:
                self.last_swipe = now
                self.start_x = palm_x
                return "RIGHT" if dx > 0 else "LEFT"

        return None

# ---------------- SCROLL DETECTOR ----------------
class ScrollDetector:
    def __init__(self):
        self.last_y = None
        self.last_time = 0
        self.SENSITIVITY = 5

    def detect(self, lm):
        if not two_fingers_up(lm):
            self.last_y = None
            return 0

        palm_y = (lm[0].y + lm[9].y) / 2

        if self.last_y is None:
            self.last_y = palm_y
            return 0

        dy = palm_y - self.last_y

        if abs(dy) > 0.01 and time.time() - self.last_time > 0.03:
            self.last_time = time.time()
            self.last_y = palm_y
            return int(-dy * self.SENSITIVITY * 100)

        return 0
