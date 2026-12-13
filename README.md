# Matrix Light Meter with Auto-Range

Team: Julien Belanger, Adam Hamade
Course: 420-302-VA Internet of Things, Fall 2026
Based on Quick Guide recipe: 6, Matrix light meter
Board: Arduino UNO R4 WiFi (bench firmware), with a Raspberry Pi running the dashboard

## What it does

The UNO R4 WiFi's built-in 12 × 8 LED matrix shows the room's light level as a bar of 0 to 12 columns. A light-dependent resistor (LDR) on A0 measures the light, and `project.py` on the Raspberry Pi turns the reading into the bar and into dashboard tiles. When the light drops below `alarm_below` (set on the dashboard, default 20), the alarm tile shows DARK and the bar blinks about once per second.

Our version adds auto-ranging: the bar's full scale switches between 0–25, 0–50 and 0–100 % so dim light still uses most of the matrix. A `lock_scale` button holds the current scale.

## Wiring

| Part | Connection |
|---|---|
| LDR divider | 5V → LDR → A0 node → 10 kΩ → GND |
| LED matrix | Built into the UNO R4 WiFi, no wiring |
| UNO R4 WiFi to Pi | USB data cable, `/dev/ttyACM0`, 115200 baud |

More light lowers the LDR's resistance, which raises the voltage at A0. The board reads it as 0–1023 and `bench.py` scales it to 0–100 %.

![Bench photo](docs/photo.jpg)

## How to run it

In every terminal:

```bash
cd ~/iot-labs/project
source .venv/bin/activate
```

1. Terminal A: `python app.py` (dashboard on port 5000)
2. Terminal B: `python project.py` (Ctrl+C to stop)
3. Open `http://PI-ADDRESS:5000/` in a browser.
4. Terminal C: `python check.py | tee docs/final.txt`

The dashboard shows the tiles light, columns, peak, alarm, scale and mode, the `alarm_below` control, and the `reset_peak` and `lock_scale` buttons.

## What we changed

### C1: Auto-ranging scale

The bar's full scale switches automatically between 0–25, 0–50 and 0–100 % to fit the light.

If the light is above the current full scale, the program moves up one range. It moves down only when the light is below 80 % of the smaller range, which stops the scale from flickering at a boundary. It changes one range per 0.5 s loop turn, so it settles within about 1 s. The bar shows the light as a percentage of the current scale, and the `columns` tile uses the same value, so the page and the matrix agree. The `scale` tile shows the current range.

### C2: Scale lock

The `lock_scale` button freezes the current scale so readings can be compared against a fixed reference.

A `locked` flag flips each time the button is pressed, and while it is set the range does not change. Light above the locked scale shows a full bar. The `mode` tile shows AUTO or LOCKED.

Each change was committed separately.

## Acceptance table

M1–M4 were run with the scale locked at 0–100 (flashlight on until the scale tile reads 0-100, then `lock_scale`). In that state the program behaves like the original recipe. The alarm and peak use the raw light, so the scale does not affect them.

| ID | Test | Expected | Observed | OK |
|---|---|---|---|---|
| M1 | Cover the LDR, then flashlight (locked 0-100) | 0–1 columns, then 11–12 | 0–1 columns, then 11–12  | YES |
| M2 | Count lit columns vs the columns tile at 3 light levels | Equal at all 3 | Equal at all 3 | YES |
| M3 | Set alarm_below above the current light | alarm DARK, bar blinks about once per second | alarm DARK, bar blinks about once per second | YES |
| M4 | Flash the light, then press reset_peak | peak holds the flash, then drops to the current light | FI peak holds the flash, then drops to the current light LL IN | YES |
| C1 | Partly cover the LDR (light about 15), then flashlight (AUTO) | scale 0-25 and about 7 columns within 1 s; then 0-100 and about 11 columns | scale 0-25 and about 7 columns within 1 s; then 0-100 and about 11 columns | YES |
| C2 | At scale 0-25 press lock_scale, use the flashlight, press lock_scale again | LOCKED, bar full, scale stays 0-25; then AUTO and 0-100 within 1 s | LOCKED, bar full, scale stays 0-25; then AUTO and 0-100 within 1 s | YES |

Last line of `docs/final.txt`: FILL IN (must be RESULT 7/7 on the UNO R4 WiFi)

## Limits and what we learned

- On the 0–100 scale, one column is 100 / 12 ≈ 8.3 points of light, so small changes do not move the bar. Auto-ranging helps in dim light: on 0–25, one column is about 2.1 points.
- With auto-ranging, the same bar length means different light on different scales, so the bar must be read together with the scale tile. This is why M1 is run locked at 0–100: in AUTO, a covered sensor (light about 6) is stretched to about 3 columns.
- The scale takes up to 1 s to settle, so pressing `lock_scale` too early can lock the wrong range.
- The LDR is not calibrated: 50 % is not a lux value, and two LDRs give different readings in the same light.
- The program reads the sensor twice a second, so a flash shorter than 0.5 s can be missed by the peak.
- On the locked 0–100 scale, light below about 4 % shows 0 columns, so the DARK blink cannot be seen.
- We learned how a voltage divider turns a resistance into a voltage the ADC can read, how splitting the work lets Python decide what to show while the firmware decides which LEDs light, and how a margin (hysteresis) keeps a switching rule from flickering at its boundary.
