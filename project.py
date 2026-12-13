import time
from bench import Board, Link

board = Board()
link = Link(title="Matrix light meter",
            chart="light",
            line="alarm_below",
            controls={"alarm_below": 20},
            buttons=["reset_peak", "lock_scale"],          # C2: lock button
            board=board)

RANGES = [25, 50, 100]   # full-scale choices, like a multimeter
r = 2                    # start on 0-100
locked = False           # C2
peak = 0.0
blink = False

try:
    while True:
        light = board.light()
        if link.clicked("reset_peak"):
            peak = 0.0
        if link.clicked("lock_scale"):                     # C2
            locked = not locked                            # C2
        peak = max(peak, light)
        dark = light < link.get("alarm_below")

        # C1: auto-range, one step per turn
        if not locked:                                     # C2
            if r < 2 and light > RANGES[r]:
                r += 1                                     # too bright: bigger range
            elif r > 0 and light < 0.8 * RANGES[r - 1]:
                r -= 1                                     # fits comfortably: smaller range
        full = RANGES[r]
        shown = min(100.0, light / full * 100)             # % of the current scale

        blink = not blink
        if dark and blink:
            board.matrix(-1)
        else:
            board.matrix(shown)
        link.send("light", light)
        link.send("columns", round(round(shown) * 12 / 100))
        link.send("peak", peak)
        link.send("alarm", "DARK" if dark else "no")
        link.send("scale", f"0-{full}")
        link.send("mode", "LOCKED" if locked else "AUTO")  # C2
        time.sleep(0.5)
except KeyboardInterrupt:
    print("stopped")
