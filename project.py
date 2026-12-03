# project.py: 6 · Matrix light meter.     Board: UNO R4 WiFi only.
# Change 1: smooth bar (mean of the last 10 readings)
# Change 2: falling peak (bar shows a peak that drops 2 points per turn)
import time
from collections import deque
from bench import Board, Link

board = Board()
link = Link(title="Matrix light meter", chart="light", line="alarm_below",
            controls={"alarm_below": 20, "smooth": 1, "falling": 1},
            buttons=["reset_peak"], board=board)

history = deque(maxlen=10)       # last 10 raw readings
raw_jumps = deque(maxlen=20)     # recent changes, without smoothing
smooth_jumps = deque(maxlen=20)  # recent changes, with smoothing
last_light = None
last_mean = None
peak = 0.0                       # highest light since reset (holds)
falling_peak = 0.0               # peak shown on the bar (falls)
blink = False

try:
    while True:
        light = board.light()
        history.append(light)
        mean = sum(history) / len(history)

        # measure how much each version jumps
        if last_light is not None:
            raw_jumps.append(abs(light - last_light))
            smooth_jumps.append(abs(mean - last_mean))
        last_light = light
        last_mean = mean

        if link.clicked("reset_peak"):
            peak = 0.0
            falling_peak = 0.0

        peak = max(peak, light)
        value = mean if link.get("smooth") >= 1 else light
        falling_peak = max(value, falling_peak - 2)
        bar = falling_peak if link.get("falling") >= 1 else value

        dark = light < link.get("alarm_below")
        blink = not blink
        if dark and blink:
            board.matrix(-1)
        else:
            board.matrix(bar)

        link.send("light", light)
        link.send("smooth_light", mean)
        link.send("bar", bar)
        link.send("columns", round(round(bar) * 12 / 100))
        link.send("peak", peak)
        link.send("alarm", "DARK" if dark else "no")
        if raw_jumps:
            link.send("jump_raw", sum(raw_jumps) / len(raw_jumps))
            link.send("jump_smooth", sum(smooth_jumps) / len(smooth_jumps))
        time.sleep(0.5)
except KeyboardInterrupt:
    print("stopped")
EOF
