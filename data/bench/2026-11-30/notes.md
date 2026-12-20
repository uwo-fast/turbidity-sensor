# 2026-11-30: column run 2, setup and start

Record for algae run 2. The plan is `docs/bench/algae-run-2-plan.md`. Inoculated 2026-11-30 at
about 22:07; the logger has run from 22:15:52. Times are local (EST, UTC−5).

## Rig

Same rig as run 1 (`../2026-11-05/notes.md`), with new printed parts.

- **Head:** A2 on the Nano's `a2`, through its SEN0189 adapter, as in run 1.
- **Sampler case:** reprinted in black, with the tubes cut to size. The riser is longer than run 1's
  22.5 cm. Length not yet recorded.
- **Actuator:** the N20 on HAT terminal M4.
- **Electronics:**
  - Pi 4B with the Adafruit 2348 motor HAT at I²C `0x60`.
  - Nano on the Pi's USB (CH340, `/dev/ttyUSB0`), running the multichannel logger at 20 ms. Its
    header: `timestamp_ms,vcc_mv,adc_counts_a0,adc_counts_a1,adc_counts_a2,adc_counts_a3`.
- **Power:** the Pi and the motor supply share one power strip.
  - `vcc_mv` read 4834–4855 before the motor supply was plugged in, and 4654–4712 after it,
    with the motor idle.
  - During bursts it ran 4635–4732.
- **Rig software:** `rig/pi/` from turbidity-sensor main at 0eea5c1, copied to the Pi on 2026-11-29.
  This replaced the copy from 94aaa2a, which predates #66. The old files are on the Pi in
  `~/rig/backup-94aaa2a/`.
- **`rig.toml` for the run:** `main`'s, with `data_dir = "~/rig-data/algae-run-2"`.
  - The rest as `main` has it: `a2`, M4, throttle 0.5 with a 1.0 kick for 1 s, a 900 s period, a
    30 s start delay, 18.5 s bursts, and `air_reference` 466.
  - sha256 `2c4c8da9…` on the Pi.
  - The service `turbidity-rig` is disabled until the culture is in.

## References

- **Dark:** 0 counts, read at the bench, as before. Not logged here.
- **Clear:** **843.4** counts.
  - DI through the line with the case closed, from `setup/clear-ref/`: 41 bursts at a 60 s
    period, 17:20–18:01. All read `ok`.
  - 843.4 is the median of the last 30 bursts: SD 2.4, range 841.5–853.5, trend +1.5 counts over
    30 min. The block medians of 10 bursts were 843.50, 843.22, 842.97 and 843.69.
  - It replaces run 1's 854.1, which was taken with run 1's case.
- **Air:** `air_reference` stays at 466, so the picker's air band is 406–526.
  - Wet air read 433–447 in `setup/bursts-di/`, and 465–524 (median 508) in the 5
    `setup/clear-ref/` bursts where air held still.
  - The band covers both. 440 would have counted the 508–524 stretches as culture.

## Tests (lid closed unless noted)

| Time | Test | Result |
| --- | --- | --- |
| about 16:55 | `rig.py motor --throttle 0.5 --seconds 3`, lid open to watch the crank. The motor supply was unplugged, so it didn't move | `a2` flat at 453 |
| about 16:57 | The same, with the motor supply on. Logged in `setup/motor-test-t050-3s.csv` | One draw and one return in 3 s. Water reached the syringe, seen by eye. Water 846, air 444 |
| 16:58–17:19 | 21 bursts in DI at a 60 s period (`setup/bursts-di/`) | All `ok`, 321–666 rows of water per burst (25 is the `thin` limit). The water level drifted 845.9 → 842.1 |
| 17:20–18:01 | 41 bursts in DI at a 60 s period (`setup/clear-ref/`) | All `ok`. The water level held flat at about 843.4 |

- **Air level:** 40 of the 62 DI bursts (4 + 36) found no air level: air never held still. Run 1c had none
  in 325 of 939 bursts. The picker doesn't use that column.
- **Between bursts:** the crank stops at random. The beam then reads water (about 843) or air
  (about 444).

## Not done

- **The lamp test from the plan** (3 × 30 min on and off in DI). Skipped by my decision on
  2026-11-30. The steps seen at lamp switches in run 1 therefore remain unexplained going into run 2.

## Medium and inoculation

`setup/medium/`: 5 bursts at a 60 s period, 22:06–22:11, all `ok`.

| Time | Contents | Level | SD |
| --- | --- | ---: | ---: |
| 22:06:31 | BG-11 only | 853.8 | 6.7 |
| 22:07:31 | Just after the inoculum went in | 829.8 | 7.6 |
| 22:08:31 | Culture | 831.8 | 5.3 |
| 22:09:31 | Culture | 831.8 | 30.2 |
| 22:10:31 | Culture | 831.9 | 3.0 |

- **Inoculation:** about 22:07, between the first two bursts (a minute or two after the
  medium-only burst). Steady by the third burst.
- **Clear in BG-11: 853.8,** one burst only, SD 6.7. BG-11 reads about 10 counts above DI here. In
  run 1, BG-11 read 851–853. The fit uses the medium's clear reading, with DI's 843.4 (41 bursts)
  as the cross-check.
- **At the start:** 831.8.
  - **Corrected 12-03:** the attenuation first logged here, 0.026, compared readings at two supply
    voltages. The clear was read at 4712 mV (lamp off) and the culture at 4855 mV (lamp on, from
    22:07:31). A lamp-on step adds about 10 counts, so the clear at 4855 mV is about 864 and the
    starting attenuation about 0.038. Both clear references (BG-11 853.8, DI 843.4) are lamp-off
    values. Correct for `vcc_mv` before fitting.
- **Riser:** cut to the model's length for the 100 mm pocket lid at 4000 mL: 315.852 mm
  (column-bioreactor `reactor.scad`, `reactor_on_100` in `just check`). "the .32 m or
  whatever the model calls for". The run is at 3.53 L, not 4.0 L; see Geometry below.
- **Volumes:** 3.0 L BG-11 plus 530 mL inoculum, so 3.53 L at 15.0 %. The plan had 200 mL into
  3.8 L (5 %). The professor advised 15 % to shorten the lag, so the culture reaches its plateau
  within the 10–14 days.
- **Geometry at 3.53 L:** from column-bioreactor `reactor.scad` with `culture_ml=3530`,
  `pocket_depth_set=100` and `riser_l_set=315.852`, with no warnings:
  - the culture stands 449.5 mm deep, with 85.5 mm of headspace;
  - the riser's end is 254.6 mm off the floor and 194.8 mm under the surface, about 30 mm above
    mid-depth;
  - at the low level the riser's end has 169.8 mm of cover (minimum 40);
  - each stroke still moves 2.6 mL of fresh culture past the beam.
- **Cary, start sample:** drawn at 22:35 (nearest burst: 22:31:41, at 829.8) and read at 22:50.
  - OD750, blanked and diluted with DI. A BG-11 blank made no noticeable difference.
  - Undiluted: 0.3017.
  - 1:1 (equal volumes, ×2): 0.1673 and 0.1687, which gives 0.3346 and 0.3374, mean 0.336.
  - **The two methods disagreed by 11 %.** That's too much at this OD: in run 1 the Cary read low
    only from about 0.7.
  - **Re-read about 23:30, same tube:** undiluted 0.3097 and 0.3103 (mean 0.3100); 1:1, ×2,
    0.3054 and 0.3086 (mean 0.3070). The methods now agree within 1 %. The first 1:1 pair was off,
    most likely in pipetting, and is excluded.
  - **Start anchor: OD750 0.31 at 22:35,** against the burst at 22:31:41 (829.8).
  - Entered in `cary-od750.csv` on 12-19 as the 1:1 re-read (0.1527, 0.1543; 0.3070).

## Run

- **22:15:52:** `turbidity-rig` enabled and started: a 900 s period, data in
  `~/rig-data/algae-run-2/`. It linked to the Nano at 22:15:54.
- **22:16:41:** first burst `ok`, 831.0, SD 1.2, 305 rows, air 451.
- **Power:** the Pi and the motor supply still share a strip.
- **22:31:41 and 22:46:41:** `ok`, 829.8 (SD 84.8, a bubble or meniscus in a steady stretch) and
  828.3.
- **Lamp:** on through the start. Switched off by hand at 02:31 on 12-01; I gave the first day
  longer. From 12-01 a timer runs it 16 h on and 8 h off: on 08:00 (planned), off at midnight.
  The Cary draws follow the plan and are not taken within 90 min of the lamp coming on, so not
  before 09:30. Run 1's lamp-switch steps make these times matter for the analysis.
- **First night (12-01, `summary.csv` up to 08:31:41 local).** All 42 bursts `ok`.
  - **Lamp on (22:16–02:16):** 831.0 → 820.3, falling about 1 count per burst.
  - **Lamp off:** a step down of 7.3 at once (820.3 at 02:16, 813.0 at 02:31:41). That matches the
    size of run 1's lamp steps, so the black case hasn't removed them.
  - **Dark (02:31–08:31):** rose 811 → 820. That isn't growth; settling or a recovery from the
    step are possible.
  - **Air level:** 451 → 419–427, approaching the low edge of the picker's band (406). If air falls
    below 406, air stretches will count as culture.
- **Lamp on at 08:40, 12-01,** by hand. 08:46:41 burst `ok`: 829.4, +10.1 on 08:31 (air level 435.7,
  +16.4).
- **The lamp steps come from the supply.** Per-minute means from `raw-20261201.csv`:
  - **Lamp off, 02:30 → 02:31:** `vcc_mv` 4854 → 4743 (−111).
  - **Lamp on, 08:39 → 08:41:** `vcc_mv` 4708 → 4848 (+140). Idle `a2` went 429.2 → 438.1 (+9)
    between bursts, with the tube in air and the motor still.
  - The lamp and the rig share one power strip. The head reads in step with the Nano's supply, as
    run 1's 130 mV switch steps did. Fix: put the lamp on a separate strip or circuit.
  - Steps already logged can be corrected from `vcc_mv`, which is in every row.
  - **Decision (12-01):** the lamp stays on the shared strip for the whole run, and nothing
    is moved while the culture runs. The steps will be corrected in the analysis from `vcc_mv`.
- **22:49:41:** `turbidity-view` restarted. It had read `data_dir` when it started on 11-29,
  so it was showing the missing `algae-run-2-setup/summary.csv`. It now shows
  `algae-run-2/summary.csv`. The rig itself was unaffected.

## Review, 12-03 23:55 (day 3)

From `summary.csv` and the raw logs, 11-30 22:16 to 12-03 23:46.

- **Bursts:** 295, of which 294 `ok` and 1 `aborted`. No gaps in the schedule, no service restarts.
  Pi: 49 °C, not throttled, 15 % of the disk used, clock synced.
- **Aborted burst, 12-03 10:46:** the Nano sent no rows for 3 s, the rig stopped the motor, and the link
  came back 1.6 s later. The 11:01 burst was `ok`. Cause unknown; nothing in the kernel log.
- **Culture:** 827 → 726 counts (2 h medians). Falling faster each day.
- **The crank is slowing:** 2.82 → 3.54 s per turn, 26 % in 73 h (shortest autocorrelation period
  per 4 h block). Run 1c slowed at about the same rate, 3.0 → 4.7 s over 6 days, and read `ok`
  until its motor mount worked loose.
- **Still rows per burst:** 308 → about 180 (`thin` is under 25). Liquid is in the beam about as long
  as before, but the signal is noisier while it stands there. Cause not known.
- **Air level:** as low as 410. The picker's air band ends at 406. Below that, air would count as
  culture. The raw rows are kept, so the run can be re-picked with another `air_reference`.
- **Lamp:** on 08:40, off 00:40 by the timer (from the `vcc_mv` steps).
- **Evaporation:** the air line has a prehumidifier, a flask of DI, and the culture level has held
  steady. No top-ups so far, and none expected.

## Review, 12-05 10:50 (day 4.5)

- **Bursts:** 434. All `ok` except 2 `aborted`, 12-03 10:46 and 12-05 10:46. No service restarts, Pi
  healthy. Still rows per burst have held at about 180–200 since 12-03, and the air level hasn't
  gone below 419.
- **Culture:** 732 → about 675 since 12-03 22:00, still rising a little in the dark each night.
- **The crank is slowing faster:** 3.54 s per turn at 12-03 18:30, 4.27 s at 12-05 06:30. That's
  0.47 s/day, against 0.24 s/day over days 0–3, and 51 % slower than at the start (2.82 s). Run 1c
  took 6 days to reach 4.7 s. Cause unknown. Plan: I check the actuator. If nothing is loose,
  raise `throttle` 0.5 → 0.6 (a `rig.toml` edit and a service restart) once the period passes
  about 5.5 s, or at the first burst that isn't `ok`.
- **A daily link drop at about 10:46:** 12-03 10:46:37, 12-04 10:46:57, 12-05 10:46:27. Each time the
  Nano sent nothing for 3 s, the rig reconnected, and the Nano's clock restarted at 20 ms.
  - `vcc_mv` held at 4813–4876 in the 5 s before each drop. Nothing in the kernel log.
  - The Pi booted on 11-29 at 10:45. Its DHCP lease renews and the desktop panel runs a PackageKit
    update check at 10:45:25 every day, about a minute before each drop. Those also ran on 12-01
    and 12-02, when nothing dropped, so they aren't shown to be the cause.
  - Run 1's daily 12:04 drop may be the same thing.
  - Cost: one burst lost on 2 of the 3 days. Left as is for the run; investigate after.
- **Actuator check (12-05):** nothing loose; friction is the likely cause. Run 1c also ran at
  0.5; run 1's 0.7–0.8 was with the earlier, higher-friction syringe.
- **Decision (12-05):** stay at `throttle` 0.5. Raise it to 0.6 only when a turn passes about
  5.5 s or at the first burst that isn't `ok`, and log the time of the change.
- **Check, 12-06 00:19:** since 12-05 10:47, 54 bursts, all `ok`, no new link drops. The culture
  went 677 → 636. The fewest still rows was 92. The crank went 4.27 → 4.54 s per turn in 16 h
  (about 0.4 s/day), so the 5.5 s trigger is about 2.4 days out.
- **12-06 10:46:** no link drop. That burst read `ok` (635.0, 149 rows). So far: drops on 12-03, 12-04
  and 12-05, none on 12-01, 12-02 or 12-06, while the 10:45:25 lease and update check run every day.
- **Possible cause of the 10:46 drops: a stall in `rig.py`, not the Nano** (#88). `on_row` writes each
  row and `fsync`s once a second inside the read loop. If an `fsync` blocks for more than 3 s, `tick`
  reports "no rows for 3 s", and the reconnect resets the Nano.
  - The daily 10:45:25 package refresh writes to the SD card about a minute before each drop.
  - Unproven: the refresh logs look the same on drop and no-drop days.
  - The fix is for after the run. I declined a `vmstat` capture during the run, so the Pi is left
    alone.

## Cary samples to 12-06

`cary-od750.csv`, from my table: draw times, OD750 against a DI blank, three reads each, with
DI dilution steps chosen to keep reads at about 0.2–0.27.

- **11-30 22:30, 0.0339:** excluded. a different read, not the start sample. The start stays
  OD 0.31, drawn 22:35.
- **12-01 22:46:** read undiluted at 0.3864 and at 1:1 at 0.4176. The undiluted read is 7.5 % lower,
  so 0.39 is already outside the Cary's linear range. Dilute from about 0.3.
- **Against the sensor** (preliminary, for checking only):
  - Each draw time is matched to the mean of its nearest two `ok` bursts; all were lamp-on.
  - Attenuation A = −ln(level/864). 864 estimates the lamp-on clear reading (the BG-11 clear of
    853.8 was taken lamp-off).
  - Fit over the 11 points from 0.28 to 1.59: OD = 0.137 + 4.78 A, R² 0.979, residual SD 0.066.
  - The residuals split by time of day. Morning draws (08:42–10:40, within 2 h of the lamp coming
    on at 08:40) all sit above the fit; evening draws sit below. The sensor drifts about 10 counts
    clearer overnight in the dark and hasn't recovered by morning.
  - Three morning draws (08:42, 09:28, 09:52) fall inside the plan's 90 min lamp-on exclusion.
- **12-06:** 00:15 and 09:28 both read 1.59. That isn't a plateau: 09:28 is a morning draw, and the
  sensor showed growth through 12-05.

## Throttle raised to 0.6, 12-09

- **Trigger reached around 12-07 17:00:** the turn passed 5.5 s (5.54 s in the 12-07 17:16 block). By
  12-08 18:00 it was about 6 s. The late 12-08 bursts showed only 2–4 separate draws, some 12–13 s
  apart. Every burst still read `ok`.
- **`rig.toml` set to `throttle = 0.6`** on 12-08 18:04; the old file is kept as
  `rig.toml.t050-backup`. The kick is unchanged at 1.0 for 1 s.
- **Restarted at 09:58:30 on 12-09** (`start: throttle 0.6, period 900 s`), so 0.5 ran until
  the 09:46 burst. Overnight 12-08 to 12-09 at 0.5: every burst `ok`, turns of 6.4–6.6 s.
- **First burst at 0.6, 09:59:00–09:59:19:** `ok`, 555.3, 270 rows, turn 4.88 s. The previous burst
  (09:46, at 0.5) read 557.5, so the change shows no step. Bursts now land at about :14, :29, :44
  and :59.
- **Culture before the change:** 624 at 12-06 00:30, 560 at 12-08 16:30, and 545–561 on the morning
  of 12-09.
- **10:46 link drop:** again at 12-08 10:47:03, after the burst had ended, so nothing was lost. That
  makes 4 of 8 days.

## Power outage, 12-10 to 12-11

- **Cut:** the last raw row is at 19:30:09 on 12-10, an idle row 50 s after the 19:29:19 burst (`ok`,
  526.8, only 60 rows). I had a 2-minute warning. No clean shutdown, and no `stop` event.
- **Back:** the Pi booted at 04:39:21 on 12-11. The service started on boot, with `throttle 0.6`.
- **Missed:** no bursts from 19:44 to 04:25, about 37. The data on both sides is complete. Every row
  of `raw-20261211.csv` has all 11 fields, so no line is torn.
- **Stale clock:** the Pi has no battery-backed clock, so it booted with the time it held at the cut.
  - The service's `start` event (00:27:26 UTC) and 17 idle rows (00:27:28–00:27:44 UTC,
    `clock_synced = 0`) carry that stale time. Their real time is about 04:39–04:40 on 12-11, and
    they sort before the rows from just before the cut. Drop them in the analysis.
  - NTP corrected the clock before the first burst, so every summary row is correctly timed.
- **First burst after the outage, 04:40:31:** 553.6, SD 41, against 526–531 on either side. The
  line had sat still for 9 h. Exclude it. From 04:55:31 the readings are back to 530–531.
- **10:46 link drops:** also on 12-09 (10:46:32) and 12-10 (10:46:32), both after the burst had
  ended. That makes 6 of 10 days.

## Failed bursts, night of 12-09 to 12-10: the culture reached the air band

From 00:44 to 02:59 on 12-10, 9 bursts in a row failed: 7 `thin` (5–18 still rows) and 2 `no_sample`
(02:44, 02:59). From 03:14 the bursts are `ok`.

- **Not mechanical.** Every failed burst shows 5–10 draws and 360–455 rows of liquid in the beam,
  228–343 of them still, as many as the `ok` bursts around them.
- **Cause: the picker's air band.** The culture read about 520–531. The band was `air_reference` 466
  ± `near_air` 60, so 406–526. With the lamp off from 00:40 (`vcc_mv` 4876 → 4712), the culture
  dropped into the band and its still stretches were dropped as air. In daylight the lamp step of
  about +10 kept it above 526.
- **Re-pick test** (`pick_samples.py` on `raw-20261210.csv`, `air_reference` 420, `near_air` 40 or 50):
  - all 96 bursts of 12-10 read `ok`;
  - the night bursts read 520–525, with 222–335 rows.
  - Near the band's edge the old band also biased `ok` bursts high, because it kept only the top
    of each stretch. Old minus new, at most: +2.5 (12-05), +1.9 (12-07), +5.6 (12-10) and +4.4
    (12-11); the median is 0.
  - Air with the new band: 394–449, and 407–459 over the whole run.
- **Live change:** `rig.toml` set to `air_reference = 420.0` and `near_air = 50.0` (band
  370–470); the old file is kept as `rig.toml.air466-backup`. Restarted at 11:09:27 on 12-11,
  between bursts. The first burst, 11:09:57–11:10:16, read `ok`: 535.7, 192 rows, air 425.0.
- **For the analysis:** re-pick the whole run with the 420/50 band. The raw data is complete. The
  `summary.csv` levels before 11:09 on 12-11 used the 466/60 band.
- **The ceiling ahead:** the culture's reading keeps falling as it grows. Near about 470 the head
  can't separate culture from air, whatever the band. This is the plan's "OD about 2.4" floor.
- **No 10:46 link drop on 12-11.**

Totals at 12-11 08:25: 955 `ok`, 2 `aborted`, 7 `thin`, 2 `no_sample`.

## Throttle raised to 0.7, 12-11

- **At 0.6 the crank kept slowing:** 4.88 s per turn on 12-09, about 5.5 s by the morning of 12-11
  (5.42–5.56 s between draws at 08:25).
- **Raised to 0.7.** `rig.toml` set at 08:45; the 0.6 file is kept as
  `rig.toml.t060-backup`. The kick is unchanged at 1.0 for 1 s.
- **Restarted at 08:47:53.** The first burst at 0.7 ran 08:48:23–08:48:42: `ok`, 542.9, 208
  rows, with draws 4.2–4.5 s apart. Bursts now land at about :03, :18, :33 and :48.
- **Lamp:** the power cut reset the timer, so the lamp didn't come on at 08:40. It came on at 08:46:25
  by the `vcc_mv` step from 4712 to 4855; my note was about 08:40, and I agree with the logged
  time. The rise from 531.3
  (08:40, lamp off) to 542.9 (08:48, lamp on) matches the usual lamp step of about 10 counts, so the
  change of throttle shows no step of its own.
- **Lamp schedule from 12-11:** the timer can't be set to a clock time. It runs 16 h on and 8 h off,
  counted from when the lamp is switched on, so from 08:46:25 on 12-11. That gives off at about 00:46
  and on at about 08:46. Switch times are taken from the `vcc_mv` steps, not from the timer.

## Growth and the end of the run (12-11)

- **Runtime:** 10 d 13 h at 11:20 on 12-11, counted from inoculation (11-30 22:07).
- **Lamp-on daily medians:** 737.7 (12-03), 654.1 (12-05), 584.9 (12-07), 560.0 (12-08), 541.7 (12-09),
  532.1 (12-10). The rise in A per day peaked at +0.073 on 12-05 and fell to +0.018 on 12-10.
  Same window each morning (09:30–11:15): 554.3 (12-09), 540.3 (12-10), 538.7 (12-11). The sensor
  shows the culture entering stationary phase. The 9 h dark of the outage may account for part of
  the last slowdown.
- **Decision (12-11):** the analysis dataset is the snapshot at 22:15 on 12-11 (11.0 d). The rig
  then keeps logging for 2–3 more days, to confirm the plateau against the Cary samples (less than
  5 % day-to-day change over 2–3 days, as in the plan). It stops after that.

## Snapshot for the analysis, 12-11 23:04

- **Taken** at 23:04:38 on 12-11 (11.04 d from inoculation), copied on the Pi to
  `~/rig-data/algae-run-2-snapshot-20261211/` while the rig kept logging. I asked at 22:15; the
  copy ran at 23:04.
- **Stored** in `rig-data/algae-run-2/`: `summary.csv`, `events.csv`, the `rig.toml` in use
  (throttle 0.7, air band 420 ± 50) and `raw-YYYYMMDD.csv.gz` (gzip -n -9). `SHA256SUMS` lists the
  uncompressed originals. Every file was checked against it after the copy and again after
  decompressing. Every file ends in a complete line.
- **Contents:** 1025 bursts, 11-30 22:16:41 to 12-11 22:55:15: 1014 `ok`, 2 `aborted`, 7 `thin`,
  2 `no_sample`. 6 `link_lost` events.
- **To exclude or correct in the analysis:**
  - drop the 17 rows with `clock_synced = 0` (12-11, real time about 04:39);
  - drop the burst at 12-11 04:40:31, the first after the outage;
  - re-pick the whole run with the 420 ± 50 air band (`pick_samples.py`). The `summary.csv` levels
    before 12-11 11:09 used 466 ± 60;
  - correct the lamp steps from `vcc_mv`;
  - note the throttle changes (0.5 → 0.6 at 12-09 09:58:30, → 0.7 at 12-11 08:47:53) and the outage
    (12-10 19:30:09 to 12-11 04:39).
- **Cary samples:** `cary-od750.csv`, up to 12-06; later ones still to be added.
- **Link drop from the snapshot copy:** `link_lost` at 23:05:27 on 12-11, relinked 23:05:32, about 50 s
  after the 166 MB copy on the Pi. The copy's disk I/O most likely stalled the logger (#88). It fell
  between bursts, so none was lost; the 23:10:15 burst read `ok` (510.6, 279 rows). The final pull
  should copy over the network straight from `~/rig-data/algae-run-2/` and take no copy on the Pi.
- **Correction to the morning's "entering stationary phase":** the 12-11 lamp-on median (12:00–23:00) is
  about 520, against 532.1 on 12-10: −12 a day, no slower than 12-10's −9.6. The small morning change
  (−1.6) came after the 9 h outage dark, so it doesn't show a plateau. Growth has slowed since 12-05 but
  hasn't stopped. At −10 to −12 a day the reading reaches the 470 air-band edge in about 3–4 days.

## Planned power outage, night of 12-11 to 12-12

- **Lab power was due off at about 00:00 on 12-12, for about an hour.** Last burst before it: 23:40:15 (`ok`, 510.8, 371 rows).
  The data since the snapshot (`raw-20261212.csv`, `summary.csv`, `events.csv`) was copied off the
  Pi over the network at 23:44.
- **Clean shutdown:** I stopped `turbidity-rig` and powered the Pi off at about 23:45. The Pi no
  longer answered ssh at 23:47. The 23:55 burst was skipped on purpose.
- **The air pump and lamp are off for the outage.** The lamp timer restarts its 16 h when power returns.
- **Recovery (12-12):** the outage ran about 3 h, not 1. The Pi booted at 03:00:55, the service started
  by itself, and NTP synced.
  - 17 idle rows have `clock_synced = 0`. They're stamped with the stale clock, 12-12 04:47:27–04:47:43
    UTC, but are really from about 03:01 EST; drop them. The `start` and `linked` events at
    04:47:25–27 UTC have the same stale stamps.
  - No raw row is torn.
  - First burst after boot: 03:02:04 (`ok`, 511.0, 317 rows, air 411.5), level with the 510.8 before.
    The bursts from 23:55 to 02:47 were missed, about 12.
  - `vcc_mv` is 4712 at 03:07, so the lamp is off.
  - The air was bubbling after the restart. The lamp stays off until I switch it on in the
    morning, and its 16 h on, 8 h off cycle counts from then. The switch time will come from the
    `vcc_mv` step.
  - **Lamp on 12-12 at 08:53:40** (`vcc_mv` 4732 → 4855). The next off is about 00:53 on 12-13. Overnight
    the reading held at 511–512 in the dark (to the 08:47 burst).
- **USB blip, 12-13 00:03:10:** I was adjusting the experiments next to the rig. The Nano's USB dropped
  (`serial port closed`, no `/dev/ttyUSB*`) and relinked at 00:03:16. It fell between bursts: the
  00:02:04 burst was complete, and none was lost. Idle `a2` (air in the tube) was 417.0 before and 418.6
  after; `vcc_mv` 4871 → 4855. No shift in the head.

## Day 12.5 review (12-13 11:13)

- **Bursts since 12-12 00:00:** 129, all `ok`.
- **Growth is slowing but hasn't stopped.**
  - Median reading 09:30–11:15 each morning: 540.3 (12-10), 538.7 (12-11, after the outage), 522.8
    (12-12), 515.4 (12-13). The last day is −7.4, an A change of +0.014 a day, against +0.073 at the
    peak on 12-05.
  - Lamp-on median 12:00–23:00: 532.1 (12-10), 517.9 (12-11), 511.4 (12-12).
- **Headroom:** in the dark the reading sits lowest, about 494 (12-13 03:02). The air band ends at
  470, about 3 days away at the current rate.
- **Link:** `link_lost` (no rows for 3 s) at 03:02:28 on 12-13, relinked 03:02:29, just after the
  03:02:04 burst closed (`ok`). None at 10:46 on 12-12 or 12-13.

## Throttle 0.8 (12-14)

- **Why:** the crank slowed again at 0.7. Debounced draw-to-draw period (median per burst, from the air-to-liquid
  crossings in the raw rows; script not yet committed): 4.30 s on 12-11 after the change, 5.28 s over 12-14 00:00–00:32.
- **Change:** `rig.toml` throttle 0.7 → 0.8, with the old file kept as `rig.toml.t070-backup`. I
  restarted at 00:45:49 on 12-14.
- **First burst** at 0.8, 00:46:19–00:46:38: `ok`, 491.6, 281 rows, period 4.44 s. The level is unchanged
  (491.9 before).

## Cary samples, 12-06 to 12-13 (entered 12-14)

- **14 rows added** to `cary-od750.csv`. Each is diluted to read 0.21–0.25. The undiluted OD is the mean × (N + 1)
  for 1:N. The replicate CV is 0.05–0.31 %.
- **OD750:** 1.65 (12-06 23:36), 1.92 (12-07), 2.16 (12-08), 2.40–2.50 (12-08/09), 2.57–2.71 (12-09/11),
  2.77 (12-11 23:59), 2.75 and 2.72 (12-12 15:50, 1:11 and 1:12, agreeing within 1 %), 2.92
  (12-13 00:02).
- **Fit against the sensor** (A from the nearest `ok` burst, 12-04 to 12-13, 17 draws): OD = −0.15 + 5.64 A,
  residual SD 0.095. Without the two below: OD = −0.10 + 5.58 A, residual SD 0.065. Morning draws sit
  above the fit (+0.11 to +0.16), as before.
- **Flagged for redo:**
  - 12-06 23:36 (1:7, 1.654): −0.28 from the fit, about 4 times the SD. Cary rose +3.9 % over 12-06
    while the sensor's A rose 0.066.
  - 12-10 09:18 (1:10, 2.346): −8.8 % from the previous evening, the only overnight fall, and a
    morning draw below the fit, where mornings otherwise sit above it.
  - Their tight replicates point at the draw or the dilution, not the Cary read.
- **Growth by Cary:** +2.4 % from 12-11 11:16 to 12-11 23:59, −1 % to 12-12 15:50, then +7 % to 12-13
  00:02. It's slowing, but there are no 2–3 days under 5 % yet.

## Export update, 12-14 11:02

- **Copied straight off the Pi over the network** at 11:01:59, after the 11:01 burst, with no copy made on the Pi (the
  12-11 copy on the Pi made the link drop). No `link_lost` during the copy.
- **Checks:**
  - `raw-20261201`–`20261211` still match the 12-11 checksums on the Pi, so they aren't re-sent.
  - The 12-11 snapshot's `raw-20261212.csv` and `summary.csv` are exact prefixes of the new ones.
  - Every file ends in a complete line, and every raw row has 11 fields.
- **Updated:** `raw-20261212.csv.gz` (now the full day), plus `raw-20261213.csv.gz`, `raw-20261214.csv.gz` (to
  16:01:38 UTC), `summary.csv` (1253 bursts, last 12-14 11:01:38), `events.csv`, `rig.toml` (throttle
  0.8), and `SHA256SUMS` regenerated from the uncompressed files.
- **The 12-11 snapshot** stays at commit d4f989e.
- **Link:** `link_lost` at 03:02:07 on 12-14, as at 03:02:28 on 12-13. Both come just after the 03:02 burst
  and recover within 2 s, with no burst lost. It's a new daily time, so watch it (#88).

## First analysis: sensor against Cary, and run 1 against run 2 (12-14)

Data: the export to 12-14 11:02. Every raw log was re-picked with the live `rig.toml` (air 420 ± 50); the result is
`rig-data/picked-algae-run-2.csv`.
- **Re-pick:** 1252 `ok` and 1 `no_motion` (12-05 10:46). Left out: the 12-03 10:46 burst (aborted live) and
  12-11 04:40 (the first after the outage), leaving 1250 bursts.
- **Lamp state** per burst comes from its mean `vcc_mv`: on above 4750 (two clusters, about 4700 and 4860).
- **The sensor's value for each draw** is the mean of `ok` bursts within 16 min, as in run 1.
- **A** = −ln(level / clear), with clear 864 for a lamp-on burst and 853.8 for lamp-off.

Cary draws used: 21 solid ones.
- **Left out:** the two flagged draws, the undiluted 12-01 22:46 read (its 1:1 is used) and the excluded 0.0339 row.
- **No burst within 16 min:** 12-10 19:48 (outage) and 12-11 23:59 (shutdown). They count for growth only.
- **The two 12-12 15:50 dilutions** are averaged.

**Sensor against Cary, run 2:**

| Fit | R² | RMS error |
| --- | ---: | ---: |
| Linear, lamp-corrected: OD = 0.096 + 5.131 A | 0.993 | 6.5 % (0.072 OD) |
| Linear, single clear 853.8 | 0.993 | 7.4 % |
| Power law, lamp-corrected: OD = 4.71 A^0.87 | 0.988 | 7.2 % |

- **Linear fits best**, and correcting for the lamp helps a little.
- **Draws at OD ≥ 0.9:** RMS 5.2 %.
- **Morning draws (08:00–12:00):** 10 of them sit on average 3.3 % above the fit's prediction; the rest sit 2.4 %
  below. Fitted without the mornings: OD = 0.051 + 5.161 A, RMS 3.5 % on the 8 draws at OD ≥ 0.9.
- **Split test:** a linear fit on the 13 draws to 12-07 predicts the 8 later ones (OD 2.15–2.92) within −10.1 to −1.0 %,
  RMS 6.0 %. A power-law fit on the same draws fails (−70 %), because the early draws span only a small A range.

**Run 1's calibration applied to run 2** (OD = 3.99 A^0.63, clear 854.1, no refit):
- above OD 1.9 it's within −8.8 to +8.7 %;
- at OD 0.3–1.6 it reads +14 to +73 % high;
- RMS 28.6 %.

At the same reading, run 2's culture had a lower OD at low density. *Corrected 12-14, see below:* this doesn't show that
the calibration differs by batch.

### Clear reference: open question (12-14)

- **The 864 lamp-on clear is weak.** It is one BG-11 burst (853.8, SD 6.7) plus an assumed +10 lamp step. Run 2's DI
  clear through the line is 843.4 (41 bursts). At OD 0.3 a 20-count clear error is about the whole signal.
- **The bench calibration of head A2 (10-29)** is OD = 5.05 A^0.71, against the 850.0 supernatant clear. Solving for the clear that puts each run 2 draw on that curve. The early draws, OD 0.28–0.45,
  need 836–846, near the DI clear. From day 2 the clear needed falls: 815 at OD 0.60, 803 at 0.95, and 784–812 at OD
  2.57–2.92. That fits a baseline drifting down 30–60 counts (a film, temperature or the supply) as well as a batch
  difference.
- **The deciding test is an end-of-run DI clear through the same line,** before the sampler comes off or the tube is
  wiped, with the lamp state logged:
  1. drain the line;
  2. rinse the riser and tube with DI;
  3. run DI bursts for 30 min or more;
  4. if possible, add 3 × 30 min of lamp on/off in DI.

  Near 800 means the baseline drifted; near 843 means the drift is in the culture.
- **Until then,** the fits above that use 864 and 853.8 are provisional.

**Growth (Cary)** — run 1's growth test runs from 11-08 10:20, three days after its inoculation and after a 1 L BG-11
top-up; run 2 runs from inoculation:

| | Run 1 growth test | Run 2 |
| --- | --- | --- |
| Start OD | 0.436 | 0.31 |
| Fastest 24 h | 0.35 /day (doubling about 48 h), 11-09/10 | 0.52 /day (doubling about 32 h), 12-02/03 |
| 90 % of max reached | day 6.5 | day 9.9 |
| Max so far | 2.35 (day 7.4); levelled at 2.2–2.35 | 2.92 (day 12.1); still rising, at 0.01–0.05 /day over 12-10 to 12-12 |

Run 1 had DI top-ups and lost air on 11-09.

**Figure:** `figures/run2-vs-cary.png` (and `.svg`):
- panel a, Cary OD against A with both runs' fits;
- panel b, Cary OD over time for both runs, on a log scale.

The scripts are in `figures/`: `repick.py` for the picks, `agreement_plot.py` for the figure and the fit,
`crank_period.py` for the crank period. Standard library only, reading only from this repository; see
`figures/README.md`. The fit quoted above is this script's output; an earlier draft of these notes said
0.087 + 5.157 A, from a version that mixed picking configs across days.
- **End-of-run procedure (12-14):** the DI clear through the same line, with the 3 × 30 min lamp on/off test in DI,
  before the sampler comes off or the tube is wiped.

## Air band narrowed to 420 ± 40 (12-14)

- **Why:** the culture's dark low was 479.8 (12-14 01:16), falling about 8 a day, so tonight's lamp-off bursts would read
  about 472, just above the 470 band edge. That is the margin where the 12-10 night bursts failed. Air over 12-13 to 12-14
  was 400.6–420.8.
- **Check first:** I re-picked all 92 bursts of 12-14 to 17:46 offline with `near_air` 40. All were `ok` under both bands,
  and the levels changed by at most 0.04.
- **Change:** `near_air` 50 → 40, so the band is 380–460. The old file is kept as `rig.toml.near50-backup`.
  I restarted at 17:50:41 on 12-14.
- **First burst:** 17:51:11–17:51:30, `ok`: 489.4, 268 rows, air 412.8.
- **Crank at 0.8:** about 3.5–4.5 s per turn through 12-14, holding.
- **Link:** dropped again at 03:02, the second night running. No burst lost.

## Settings log, run 2

| When (EST) | Change | Backup on the Pi | Why |
| --- | --- | --- | --- |
| 11-30 22:15:52 | start: throttle 0.5, air 466 ± 60, period 900 s | – (this file is `rig.toml.t050-backup`) | run start |
| 12-09 09:58:30 | throttle 0.5 → 0.6 | `rig.toml.t050-backup` | crank slowed to about 6 s per turn |
| 12-11 08:47:53 | throttle 0.6 → 0.7 | `rig.toml.t060-backup` | crank at 5.5 s per turn |
| 12-11 11:09:27 | air 466 ± 60 → 420 ± 50 | `rig.toml.air466-backup` | 12-10 night bursts failed in the air band |
| 12-14 00:45:49 | throttle 0.7 → 0.8 | `rig.toml.t070-backup` | crank at 5.3 s per turn |
| 12-14 17:50:41 | air 420 ± 50 → 420 ± 40 | `rig.toml.near50-backup` | dark level nearing 470 |
| 12-15 23:28:41 | end-of-run DI test: `period_s` 900 → 60, `start_delay_s` 30 → 5, `data_dir` → `algae-run-2-end` | `rig.toml.run2-final` (the run's config) | 1-minute bursts for the DI clear |
| 12-16 12:58:41 | air 420 ± 40 → 465 ± 40 | `rig.toml.di-dirty` | cleaning raised the air level to the band edge |
| 12-16 13:37:32 | throttle 0.8 → 1.0 | `rig.toml.t080-di` | the spent syringe stalled at 0.8 |
| 12-16 14:27:01 | throttle 1.0 → 0.8 | – | back to the run's throttle for the culture reading |
| 12-16 19:05:10 | `data_dir` → `algae-run-2-bench` | – | separate folder for the dilution series |
| 12-16 23:58:27 | throttle 0.8 → 0.95 | – | finish the series faster |

Tonight's restarts are in `rig-data/algae-run-2-end/events.csv` and `rig-data/algae-run-2-bench/events.csv`;
the times above are EST and the events are UTC. The syringe was replaced on 12-16 between the 13:37 and
14:27 restarts; it sits outside the beam, so the optical readings either side are comparable.

The times are restarts, taken from `events.csv`. `cp -p` keeps each backup's time stamp, so a backup's mtime is the time of the
edit before it: the 0.6 edit was made at 12-08 18:04 and applied at the 12-09 09:58 restart. `rig.toml.setup-backup`
(11-29) and `rig.toml.run1c-backup` (11-07) are older, from before run 2. Restarts at boot after the outages (12-11
00:27 and 12-12 04:47 UTC, both stale stamps) changed nothing.

## Power outage, 12-14 18:00–18:30

- **Reported:** power out about 18:00–18:30 on 12-14. Unplanned; the Pi was not shut down cleanly.
- **Last burst before:** 17:51:30, `ok`, 489.4. Missed: the 18:06 and 18:21 bursts.
- **Boot:** the Pi booted at 18:29:27, NTP synced and the service started by itself.
  - The `start` and `linked` events carry stale stamps, 22:56:58–22:57:00 UTC (really about 18:29 EST).
  - 17 idle rows in `raw-20261214.csv` have `clock_synced = 0`, 22:57:00–22:57:16 UTC; drop them.
  - No raw row is torn.
- **First burst after boot:** 18:30:37, `ok`, 478.7, 230 rows, air 403.8. It looks normal, unlike the 12-11 04:40
  one, but flag it.
- **Lamp:** off since the outage. `vcc_mv` is 4712 from boot, against about 4860 lamp-on, and the level dropped
  about 11, to 478.7, the usual lamp-off step. It was due on until about 00:53. Readings 478.7–483.1 to 19:45.
- **Air:** bubbling after the outage.
- **Lamp plan (12-14 20:00):** switch on now, off by hand at about 00:53, then on at about 08:53 on 12-15, which
  restarts the timer's 16 h on the usual schedule. That costs about 2 h of light (18:00 to about 20:00). Switch times
  will come from the `vcc_mv` steps.
- **Lamp on, 12-14 20:05:06** (`vcc_mv` 4732 → 4855). The supply switched several times until 20:05:43, dipping to
  4635–4712, and has held at about 4855 since. Lamp off from about 18:00 to 20:05, about 2 h.
- **Lamp off by hand, 12-15 00:51:46** (`vcc_mv` 4855 → 4752). Last lamp-on burst: 00:45, 483.6.
- **Lamp on, 12-15 09:36:16** (`vcc_mv` 4712 → 4834), 43 min later than planned. The timer's 16 h then ends at about
  01:36 on 12-16. Dark from 00:51:46 to 09:36:16, 8 h 44 min.
- **Night of 12-14 to 12-15:** 35 bursts from 00:51 to 09:30, all `ok`. The level was 473.4–482.5, rising slowly in the
  dark as on earlier nights; the 460 band edge held. Air was 399.9–415.1. No `link_lost`, including at 03:02.
- **Syringe barrel check, added to the end-of-run steps (12-15):**
  - Reactor-run-1 found algal build-up on its syringe barrel ("a ring or two"). Rinsing the barrel restored both the motion
    and the optical scale.
  - Column-run-2's slowing crank needed throttle 0.5 → 0.8 with nothing loose, which fits the same fouling.
  - The check: photograph the barrel in place before draining, then remove the syringe after the DI test and record
    what is on the barrel.
  - The DI clear runs through the same syringe, so a barrel cleaned by the rinse could change it. Note this alongside the
    result.
- **Stall detection:** `rig.py` gives `no_motion` when a burst swings less than `min_swing`. Column-run-1's 11-15 stall
  gave 135 `no_motion` bursts. Column-run-2 has had none from a stall.
- **Motor:** column-run-2's N20 was new for this run, not the one column-run-1 used (12-15). It has done 1352 bursts
  to 12-15 12:00 with no stall.

## End of run plan (12-15, agreed)

- **End:** 22:15 on 12-15, 15.0 days after the logger start (11-30 22:15:52).
- **Before 22:15, riser still in the culture:**
  - photograph the syringe barrel in place;
  - final Cary draw;
  - dry weight from the final culture, neat, 1:1 and 1:3 in medium, each filtered in triplicate with a Cary read of
    the same dilution (issue #30).
- **22:16, after the 22:15:37 burst:**
  1. Final pull over the network.
  2. Stop the service.
  3. Riser into a beaker of DI.
  4. Swap in `~/rig/end-clear.toml` (prepared 12-15): the same as `rig.toml` (throttle 0.8, air 420 ± 40) except
     `data_dir` `~/rig-data/algae-run-2-end`, `period_s` 60 and `start_delay_s` 5.
- **DI test, before any cleaning:** riser straight from the culture into DI, nothing rinsed, opened or wiped. 30 min or
  more of DI bursts with the lamp as it is (on), then 3 × 30 min of lamp off, on, off. The lamp state comes from `vcc_mv`.
  The first DI clear is the one that decides drift against the culture.
- **Second DI clear, after cleaning:** after the barrel check, clean the syringe and refit it, then 20–30 min of DI bursts
  in the same folder, with the lamp state noted.
- **After:** stop, remove the syringe, record the barrel, final pull of the end data.

## Cary samples, 12-13 to 12-15 (entered 12-15)

- **4 rows added.** The 12-13 11:48 and 12-14 00:29 draws are at 1:12; the 12-15 00:49 and 12:46 draws at 1:13. Replicate CV
  0.21–0.40 %.
- **OD750:**
  - 2.925 (12-13 00:02, already logged)
  - 2.955 (12-13 11:48)
  - 2.994 (12-14 00:29)
  - 2.931 (12-15 00:49)
  - 2.945 (12-15 12:46)
- **Plateau by Cary:** +2.4 % from 12-13 00:02 to 12-14 00:29, then −2.1 % to 12-15 00:49. That is under 5 % for 2 days
  running: stationary phase at OD about 2.93–2.99 from 12-13.
- **The sensor kept falling while the Cary held:**
  - The nearest-burst level went from 502.5 (12-13 00:02) to 484.1 (12-15 00:41), both lamp-on, an A rise of 0.037.
  - The provisional fit reads that as about +0.19 OD; the Cary moved +0.006.
  - So from 12-13 the sensor falls about 9 counts a day with no OD750 change. It is undecided whether this is baseline drift
    in the line (fouling) or the culture changing optically in stationary phase. The DI clear taken before any cleaning
    decides it: a clear fallen by about the same amount means drift; a clear near 843.4 means the culture.
  - The 06–12 h medians were already falling 10–17 counts a day from 12-09, before the Cary plateau. Reactor-run-1's head showed no drift over 9 days (−0.15 counts a day), so the line, not the head, is the
    suspect.

## End of column-run-2 (12-15)

- **Stopped at 23:01:42 on 12-15**, 15.03 days after the logger start. The last culture burst was 23:00:37, `ok`.
  The riser was still in the culture, and the barrel photo, the final Cary draw and the dry weight draws were done
  before it moved.
- **Final pull:**
  - copied over the network after the stop, matching the checksums taken on the Pi;
  - `raw-20261214.csv` (now the full day), `raw-20261215.csv` and `raw-20261216.csv` (to 04:01 UTC);
  - `summary.csv`, `events.csv`, and `rig.toml` as run (throttle 0.8, air 420 ± 40, period 900 s; kept on the Pi as
    `rig.toml.run2-final`);
  - `SHA256SUMS` regenerated;
  - the earlier files and the 12-14 export are exact prefixes of the new ones.
- **Totals:** 1396 bursts, 11-30 22:16 to 12-15 23:00. 1384 `ok`, 7 `thin` (12-10 night), 3 `aborted`, 2 `no_sample`.
  11 `link_lost` events.
- **New `aborted` burst at 18:30:41 on 12-15:** `link_lost` (no rows for 3 s) during the burst, relinked at 18:30:42;
  770 rows, level 478.4. Leave it out.

## End-of-run DI clear, before any cleaning (12-15/16)

- **Setup:** riser straight from the culture into a beaker of DI at about 23:26. Nothing was rinsed, opened or wiped.
  Config `end-clear.toml`: the run's settings but `period_s` 60, data in `rig-data/algae-run-2-end/`. Started 23:28:41,
  stopped 00:08:20. 40 bursts: 39 `ok`, 1 `no_motion` (23:59).
- **Flush:** the first burst (23:29) read 774.7, SD 22.5, still clearing culture. It was steady from 23:30.
- **Lamp on, 23:30–23:48** (`vcc_mv` about 4862): 17 bursts, median **788.4**, SD 2.1, range 785.5–793.4, still creeping
  up about 5 counts over the 18 min. Last 5 bursts: median 789.8.
- **Lamp off by hand at 23:48:06** (`vcc_mv` 4855 → 4732).
- **Lamp off, 23:50–00:08** (`vcc_mv` about 4724): 18 bursts, median **781.9**, SD 2.9, range 775.6–788.2.
- **Lamp step in DI:** about −6.5 to −8, against about −7 to −10 in the culture. Most or all of the culture's lamp step is
  in the head and supply, not the culture.
- **Against the start:**
  - the setup DI clear, 843.4, was lamp-off; the lamp-off DI now reads 781.9, which is **−61.5 counts (−7.3 %, ΔA 0.076)**;
  - the line's clear fell over the run by about as much as the culture's unexplained late fall and more;
  - *Revised 12-16:* this alone doesn't show drift built up over the run. A clear falling steadily to 781.9 makes the late
    draws fit worse, not better: on all 25 draws the median error goes from 5.4 to 6.7 %. So the low clear may be something present only at the end: an unfinished flush, culture carried into the
    beaker on the riser's outside, or a film that formed late.
- **Caveats:**
  - one flush of about 30 min;
  - whether the DI beaker stayed clear of culture carried on the outside of the riser wasn't checked.
- **Motion:** the 23:59 `no_motion` and several bursts with fewer rows (87–134 from 00:00) suggest the syringe is sticking.
- **Left overnight:** stopped 00:08:20, the syringe parked down and empty, the riser in DI, the air on in the column, the
  lamp off.
- **Next (12-16):**
  1. photograph the barrel;
  2. read last night's DI beaker on the Cary at OD750 against fresh DI, to check for carry-over;
  3. clean and refit the syringe;
  4. DI clear through the clean line, run until the creep is under about 1 count per 10 min;
  5. if it still reads well below 843, clean the FEP tube in place and read the DI clear again;
  6. riser into the column, the culture through the clean line, about 15 min;
  7. harvest and run the bench dilution series.

## Final re-pick, whole run (12-16)

- **`rig-data/picked-algae-run-2.csv`** now covers all 1396 bursts, picked with air 420 ± 50 (the final `rig.toml` with
  `near_air` 50). 1395 `ok`, 1 `no_motion` (12-05 10:46). The earlier 1253 picks are unchanged.
- **Don't use 420 ± 40 for the whole run.** Wet air reached 455–462 on 12-03 and 12-04, so the 380–460 band takes air
  stretches as sample: 12-04 14:16 reads 484.2 instead of 731.4, and 15:31 reads 656.1 instead of 733.9.
- **420 ± 50 picks the late nights too:** after 12-14 17:50 every burst is `ok` under both bands, within 0.75 counts. The
  narrower band was only needed live, for the rig's own picks near the edge.
- **Exclusions stay as before:** the `aborted` bursts (12-03 10:46, 12-15 18:30), 12-11 04:40, and the `clock_synced = 0`
  rows.

## Line inspection, 12-16

- **Fouled** (photos to be filed):
  - green speckled deposit on the inside wall of the clear tube between the luer adapter and the steel riser, densest near
    the riser end;
  - green streaks on the syringe barrel at the plunger (flange) end;
  - a yellow-green tint in the luer hub.
- **Column-run-1's line, the shorter run, for comparison:** a much lighter, sparse speckle in the same tube.
- **Carry-over ruled out:** last night's DI beaker (4000 mL) read the same as fresh DI on the Cary.
- **Reading:** the line was fouled at the end of the run, consistent with the low end clear (781.9 against 843.4). Whether
  it built up steadily or late is still open (see the 12-16 revision above).

## The air reading tracks the fouling (12-16)

Each burst logs an air level through the same tube, so a film in the beam should dim it too. Daily medians of `air_level`
from the final picks, `ok` bursts, baseline 430.6 (11-30 to 12-01):

| Day | Air median | Factor | 843.4 × factor |
| --- | ---: | ---: | ---: |
| 12-01 | 430.0 | 0.999 | 842.3 |
| 12-03 | 428.7 | 0.996 | 839.7 |
| 12-05 | 433.2 | 1.006 | 848.7 |
| 12-06 | 427.8 | 0.994 | 838.0 |
| 12-08 | 418.7 | 0.972 | 820.1 |
| 12-10 | 420.1 | 0.976 | 822.8 |
| 12-12 | 418.7 | 0.972 | 820.1 |
| 12-14 | 410.1 | 0.953 | 803.4 |
| 12-15 | 406.8 | 0.945 | 796.9 |
| DI test | 404.9 | 0.940 | 793.1 |

- **It predicts the end clear, within about 2 %.** Lamp states must match: 843.4 is a lamp-off clear, so compare lamp-off
  air. Early lamp-off air (12-01 to 12-05) is 428.3 and the DI test's lamp-off air is 404.5, a factor of 0.944. That gives
  843.4 × 0.944 = 796.5 against the measured 781.9, so **+1.9 %, 15 counts high**. (An earlier note here said 0.6 %; that
  mixed lamp states.) So the air channel sizes the film to a few per cent
  with no extra hardware and no DI flush.
- **The fouling is gradual, not late.** Air is flat to 12-06, then falls steadily, about −1 % a day from 12-07. That answers
  the open question: the film builds from about day 6.
- **A fit on this run can't judge the correction.** Scaling the clear by the air factor per burst gives
  OD = 0.023 + 5.613 A, R² 0.990 and RMS 9.5 %, against 0.100 + 5.111 A, R² 0.992 and RMS 5.8 % with a fixed clear. But in
  a growth run time and OD rise together, so a fit on the same run's draws absorbs a slow drift into its coefficients and a
  fixed clear always wins. This comparison is not evidence either way . The fair test applies
  an independent calibration, column-run-1's or the 12-16 bench series, with and without the correction.
- **Why a bare ratio may still not transfer:** with air inside, the tube refracts differently than with water, so the same
  film need not attenuate both by the same factor. The transfer is measurable: with the DI clear and its air level taken
  before and after the tube is cleaned, water factor = clear_after / clear_before, air factor = air_after / air_before,
  and the transfer is their ratio. Log `air_level` in both phases.
- **Reading:** the air channel is a good drift *monitor*: it flags fouling in-run and sizes the end clear to about 2 %.
  Whether a bare ratio also *corrects* for drift is untested; the before-and-after clears today give the transfer.

## Cleaning the line, 12-16 — worked first time

- **Beam position:** the beam crosses the upper half of the exposed tube window, nearer the luer barb and away from the
  silicone sleeve at the steel riser. The deposit is present there but lighter; the dense band sits at the riser end,
  outside the beam.
- **Syringe:** soaked in a beaker of soapy water, flushed in and out, rinsed with DI.
- **Luer barb and FEP tube:** a delicate task wipe (Kimwipe) pulled through. The wipe is folded to a diagonal corner;
  that leading corner is slightly damp and wipes the deposit off, and the dry remainder follows and dries the bore.
- **Silicone sleeve and steel riser:** soapy water, then rinsed.
- **Result:** all parts came clean, with the green visible on the used wipe. No part needed replacing, so nothing was cut
  or discarded.
- **For the paper:** this is a 10-minute maintenance step with ordinary lab consumables, no solvent and no spares. Worth
  stating as the counterpart to the fouling finding.

## DI clear after cleaning, 12-16

> **Confounded (noted 12-16).** Cleaning required the FEP tube to be taken out of the case and refitted, so it is
> shifted and rotated relative to the beam. Every before-and-after comparison below therefore spans both a cleaning and
> a geometry change, and the two cannot be separated. Read the numbers as measured, not as the effect of the film. The
> 0.72 air-to-water transfer and the "2 % better than the setup clear" both carry this caveat.

Measured from the raw rows directly (median of the air cluster 380–560 and the liquid cluster 600–999), so the picker's
air band can't bias it. Both DI phases are lamp-on, hours apart, same assembly apart from the cleaning.

| | Air | DI water |
| --- | ---: | ---: |
| Before cleaning (12-16 04:30–04:48 UTC) | 405.8 | 788.0 |
| After cleaning (18:04–18:20 UTC) | 463.1 | 866.3 |
| Change | **+14.1 %** | **+9.9 %** |

- **The live picks agree** once `air_reference` was raised to 465 (`near_air` 40) to follow the cleaned air level: three
  bursts at 18:36–18:38 read 867.88, 867.81 and 867.75, SD 0.18–0.57, air 468.3–468.8. That is the tightest clear in the
  run.
- **Full recovery, and a little more.** The lamp on-to-off difference in DI is 6.2 counts, so the cleaned line is about
  860.1 lamp-off, against the setup clear of 843.4: **+2.0 %**. All 61 counts lost over the run came back. Nothing was
  permanently degraded and nothing was a change in the culture: it was film, removed with a damp wipe.
- **Air-to-water transfer measured:** ln(866.3/788.0) / ln(463.1/405.8) = **0.72**. The water path sees about 0.72 of the
  attenuation change the air path sees, which is why a bare air ratio over-corrects. This is the coefficient a drift
  correction needs; it comes from one cleaning step, so treat it as provisional until a second one repeats it.
- **Config for these phases:** `air_reference` 420 → 465 and `near_air` 50 → 40 at 13:40 (`rig.toml.di-dirty` keeps the
  previous), throttle 0.8 → 1.0 at 13:45 (`rig.toml.t080-di`) after the syringe stalled.

### Syringe life

- **The disposable 5 mL syringe is spent** after one 15-day run, about 1400 draws, plus a soapy wash. It stalled at
  throttle 0.8, which it had run all month, and still stalled at 1.0. I replaced it.
- The syringe is outside the beam, so replacing it doesn't disturb the optical readings above.
- **For the paper:** the syringe is a per-run consumable, and the line is a maintenance item, not permanent hardware.

### USB link

- The Nano's CH340 link dropped during the syringe swap and would not stay up: the kernel log shows it attach to
  `ttyUSB0` and disconnect 1.6 s later. A loose connector or a tired cable, not software. It may also explain some of the
  11 brief `link_lost` events during the run.

## Culture through the cleaned line, 12-16 14:32–14:37

> **Confounded the same way:** the optical path was reassembled between the run and this reading, so the attenuation
> comparison against the run cannot be attributed to the film. The Cary pairing (OD 2.940) is unaffected.

- **Clean-line DI clear, lamp on, throttle 0.8:** 867.0–867.4, matching the 866.3–867.9 at throttle 1.0. Throttle does not
  shift the level.
- **Culture, 6 bursts:** 567.0, 567.3, 567.6, 568.2, 568.5, 568.6. Air 457–469. Steady, SD 2–6 per burst.
- **Against each phase's own clear** (which cancels the film):

  | | Culture | Clear | A = −ln(L/clear) |
  | --- | ---: | ---: | ---: |
  | 12-15, fouled line, lamp on | 480.8 | 788.0 | 0.494 |
  | 12-16, clean line, lamp on | 567.8 | 866.6 | 0.423 |

- **The film alone predicted 529; it reads 568.** Attenuation fell 14.4 % in about 15.5 h against each phase's own clear.
- **Settled value:** the reading drifted down for about 20 min after the riser went back in, then held. Over 14:32–16:32
  it is 563–565, and the two-hour settled value is **563.1**, spread about 1 count. Use that, not the 567–568 taken while
  it was still equilibrating.
- **The culture had not changed.** A Cary draw at 14:42, paired with the burst at that moment (566.97), gave **OD 2.940**
  against 2.945 on 12-15 12:46: **−0.16 %**. The air was bubbling throughout, so there was no settling either. An earlier
  version of this entry concluded the sampled culture was "genuinely thinner"; that is wrong and the Cary disproves it.
- **What the difference is instead:** the optical path was reassembled between the two readings, so the comparison spans a
  cleaning *and* a geometry change. It cannot be attributed to the film, and the 1.73 × "fouling bias" reading of it was
  withdrawn (see below).
- **Context:** the lamp was off longer than usual overnight. The rig was stopped 00:08–12:58, so there are no
  `vcc_mv` rows to time the switches; the lamp is on now. In stationary phase an extended dark period costs biomass to
  respiration, which would show as a real drop.
- **Deciding check:** a Cary draw at 14:40 on 12-16, before harvest and mixing. About 2.5 means the bulk culture thinned;
  about 2.95 means the bulk is unchanged and the sampler sees a stratified layer.

## Reassembly changes the optical path (12-16)

- Cleaning means removing the FEP tube from the case and refitting it, so it shifts and rotates in the beam. The tube is
  the cuvette; its placement is part of the calibration.
- **Consequence:** nothing measured after the 12-16 cleaning is directly comparable with the run, and the bench series run
  after it calibrates the current assembly, not the one that produced the run's 1396 bursts.
- **Open and cheap to settle:** a reassembly repeatability test. Take a DI clear, disassemble and refit exactly as for
  cleaning, repeat 3–4 times. The spread gives the geometry term. If it is a count or two, calibration survives cleaning
  and the comparisons above become usable; if it is per cent, a calibration must follow each cleaning.
- Run 1 and run 2 also used different printed cases and tubes (same board and adapter), so their calibrations are not
  expected to match: run 1 slope 4.47, run 2 5.12, with air baselines 470.9 and 430.6.

## The lamp step is the shared supply, settled 12-16

- The lamp, Pi and Nano share one USB supply block; the motor HAT is on its own 12 V supply and its own outlet. The rail
  moves 123–164 mV at each lamp switch and the reading steps with it.
- **Proof, from run 1's own data:** A1, a second head in DI inside its own sealed case, on the same Nano and rail, never
  touching the column, steps at every switch (+5.1 to +7.3 counts for +128 to +141 mV). Its sample never changed and its
  case is light-tight, so the step cannot be optical. See `../2026-11-05/notes.md`.
- **History, for the write-up:** the step was first seen in run 1 and attributed to light passing through the grey
  printed case. The sampler was reprinted in black for run 2 to block it, and the step persisted. The evidence is in the
  pre-inoculation `medium` setup run, with the black case and the tube full of BG-11:

  ```
  11-30 22:07:38 EST   vcc 4712 -> 4834 (+122 mV)   a2 824.25 -> 831.19 (+6.94)
  ```

  That is +0.84 %, the same size and sign as every later step, and it cannot be the inoculum, which drives the reading
  down. It is the only supply step above 100 mV in any of the four setup files, so it was a single switch rather than a
  repeated test. So the optical hypothesis was refuted before run 2 began. The supply coupling was identified partway through run 2, and the shared block
  was deliberately left in place for consistency within the run.
- **Why it is worth characterising rather than hiding:** shared supplies are common in low-cost builds, and the rig logs
  `vcc_mv` beside every reading, so the coupling is detectable after the fact in anyone's data. Best practice is a
  separate supply or proper power management; this documents what happens when that is not available.
- **Normalising it is not a single multiplier.** The step per mV grows as the sample gets denser: about 0.015 counts/mV
  at a clear blank on A2, rising to about 0.09 at mid density; the blank figure rests on two dark bursts and should be
  taken from the finished 12-16 bench series, which measures this at five levels. Quote the head with the figure: A1 in
  DI gives 0.03–0.06 counts/mV.
- **Verdict counts.** The live `summary.csv` records 1384 `ok`, 7 `thin`, 3 `aborted`, 2 `no_sample`; the offline re-pick
  gives 1395 `ok` and 1 `no_motion`. Both are right: `pick_samples.py` does not model `aborted`, which is a link-loss
  condition rather than a picking outcome, so those three re-pick as `ok`. Use the live verdicts for what the rig did and
  the re-pick for levels; exclude the aborted bursts either way.

## Bench dilution series through the cleaned line, 12-16/17

Seven dilutions of the harvested culture in quarter-strength BG-11, 200 mL each, measured through
the cleaned line on the reassembled optical path. Readings in `bench-dilution-2026-12-16.csv`;
raw logs in `rig-data/algae-run-2-bench/`. Quarter-strength BG-11 was used so the cells kept ionic
support while stretching the remaining medium; the diluent is the same for every level and for the
blank, which is what the measurement needs.

- **Clear reference: 868.23**, from a 25-minute blank, 35 settled bursts, sd 0.13, standard error
  0.02 counts. The opening blank of the session read 863.6; the line was still equilibrating after
  the reassembly, and the closing blank (868.1) agrees with the long one. Use 868.23.
- **Levels, lamp on, with the lamp-off value from a deliberate flip at every level:**

  | Level | Cary OD750 | Sensor, lamp on | Sensor, lamp off | Step |
  | --- | ---: | ---: | ---: | ---: |
  | blank | – | 868.23 | 861.7 | +2.2 |
  | B | 0.169 | 861.0 | 858.0 | +3.1 |
  | 1 | 0.318 | 851.4 | 846.8 | +4.6 |
  | A | 0.552 | 843.1 | 837.3 | +5.8 |
  | 2 | 0.869 | 817.3 | 809.3 | +8.0 |
  | 3 | 1.746 | 716.9 | 703.1 | +13.8 |
  | 4 | 2.311 | 638.2 | 629.6 | +8.6 |
  | 5 | 3.048 | 566.9 | 556.9 | +11.6 |

- **The response is a power law, not a line:** OD = 5.75 A^0.715 with A = −ln(level/868.23),
  R² 0.990 in log space. A straight line leaves a 56 % residual at the dilute end. **Column-run-1
  fitted the same form independently on a different case and tube, OD = 3.99 A^0.63.** Column-run-2's
  linear fit is the odd one out; it held over its range because the fouling drift grew with the
  culture and masked the curvature.
- **Residuals:** +11 %, +9 %, −16 %, −11 %, +1 %, +7 %, +3 % from dilute to dense. Above OD 1.7 the
  fit is within a few per cent. Below OD 1 it scatters.
- **Why the dilute end scatters — a resolution floor, not a calibration error.** The signal below
  the blank is 7.2 counts at B, 16.8 at level 1, 25.1 at A, against burst-to-burst scatter of about
  1 count. B's 11 % is about one count, so it is inside the noise; level 1 is marginal. **A is the
  one genuine outlier**: making it fit needs 5.5 counts, five times the scatter, and nothing
  explains it. The engineering statement is that the useful floor of this head in this geometry is
  about OD 0.3, set by counts of signal.
- **Ruled out as causes of the scatter:** the Cary's linearity (further dilution of the existing
  cuvettes halved the readings cleanly); the undiluted-versus-diluted bias (applying the 7.5 %
  correction moves RMS only 9.6 % → 7.8 %); and a time-bracketed clear reference (worse, 10.6 %).
- **Dilution accuracy does not enter the calibration.** The beakers were poured, not pipetted, and
  the implied stock OD falls from 3.38 at the most dilute to 3.05 neat. Each level's own Cary read
  is its reference, so pour accuracy is irrelevant; the trend is recorded only because it is real.
- **Supply response, five signal levels, constant fouling in one session:** the step per mV grows
  with density, from 0.015 counts/mV at the blank to about 0.09 at mid density. That is the curve
  needed for a row-level normalisation to a fixed bus voltage, and it is why a single multiplier
  does not work.
- **Limitations.** One session, one assembly, no replicate at any level. The series calibrates the
  reassembled path, not the one that produced the run's 1396 bursts, so it cannot validate the run's
  own calibration until the reassembly repeatability test is done. The syringe was spent by the end
  and the sampler is out of service pending replacements.

## Growth phase affects the response (12-17)

The bench curve, OD = 5.751 A^0.715, applied unchanged to the run's draws reads high, and the gap
closes as the culture ages. Median ratio of the run's A to the A the bench curve wants at the same OD:

| Window | Draws | Clear 864/853.8 | Clear 843.4 |
| --- | ---: | ---: | ---: |
| to 12-06, exponential | 10 | 2.14 | 1.59 |
| 12-06 to 12-12 | 9 | 1.58 | 1.49 |
| 12-12 on, plateau | 6 | 1.42 | 1.36 |

- **The decline runs against fouling**, which grew through the run and would push the ratio up. So part of
  the gap is the culture, not the line or the reassembled path: the bench cells were harvested in
  stationary phase, and the run approaches the bench curve as it reaches that phase. Consistent with
  Griffiths 2011 on pigment content changing through the growth cycle (already cited in paper 102).
- **The direction is robust, the size is not, and the size grows with the clear.** The fall from
  exponential to plateau is 34 % with the lamp-matched clear (864/853.8) and 14 % with the fixed DI clear
  (843.4). The early draws have small A and are hypersensitive to the clear, so a higher clear inflates
  them most. That is the clear-reference question above, not a separate confound.
- **Convention for the write-up:** use the measured DI clear, 843.4 from 41 bursts, rather than 864, which
  is one BG-11 burst plus an assumed lamp step. State it, and show the sensitivity.
- **What would measure the phase's share directly:** a short dilution series from a growing culture on the
  same assembly. Not done, and out of scope for this revision; future work.

## Scope of this revision (12-17)

The run and its characterisation are closed after the reassembly repeatability test. Remaining items are
future work or reviewer questions, each with a concrete answer or a named experiment:

| Open | What would settle it |
| --- | --- |
| Bench-to-run transfer | **Answered 12-19:** rebuild scatter is 0.57 % of the clear, 1-5 % of OD above OD 1, so it is not the main term; see below |
| Growth-phase share of the gap | Dilution series from a growing culture, same assembly |
| Clear reference at low OD | A long blank at the start of a run, as taken on 12-16 |
| Rail coupling | A separate supply for the lamp; the rig logs `vcc_mv` either way |
| Low-OD resolution, floor about OD 0.3 | A longer path or a brighter source; a design change, not a calibration |
| Actuator force margin | Measure what the crank delivers in grams, against the 138 g new and 1575 g worn syringes |
| Fouling | Cleaning interval; the air channel flags it in-run |

## Planned: syringe plunger force, fresh against used (12-18)

To be done after the reassembly test, once the column syringe comes off.

- **Method:** press the plunger against a scale and record both the breakaway force and the steady force
  through the stroke. Breakaway is what causes the stalls. Rinse every barrel with DI first, including the
  fresh one, so stiction on a dry barrel does not flatter the used one.
- **Conditions:** fresh from the same package, used, and rinsed-used. The third is nearly free and answers
  whether rinsing restores the force fully or only part way.
- **Also measure what the actuator can deliver** through the crank, not only what each syringe demands. The
  used-against-fresh ratio characterises the consumable; force against the drive's capability gives the
  design margin.
- **Samples available**, which cover stroke count and rinse state between them:

  | Sample | Strokes | Days in culture | Rinse state |
  | --- | ---: | ---: | --- |
  | Fresh, same package | 0 | 0 | – |
  | Column-run-1 | about 856 | 8.3 | **Never rinsed.** Whole sampler kept intact in a sealed bag; checked 12-18, still wet, not dried out |
  | Column-run-2 | 1396 at 900 s | 15 | Soapy wash on 12-16, then stalled again the same day |
  | Reactor-run-1 | about 3380 | 13.7 | DI rinse on 12-15, ran three more days, unrinsed since |

  Column-run-1's is the clean "used, never rinsed" condition. Column-run-2's cannot serve as that: it was
  washed on 12-16 for the bench testing, so it is a rinsed sample — and a useful one, because the wash did
  not restore it enough to keep running. Reactor-run-1's duty ran at 120-300 s against a specced 900 s, so
  stroke count and contact time are confounded in that sample.
- **Rinsing looks partial, twice over.** Column-run-2's syringe stalled again the same day it was washed, and
  reactor-run-1's failed three days after its rinse. The fresh-against-rinsed force comparison puts a number
  on how much a wash gives back.
- **Force already bracketed without a gauge, reactor-run-1:** a fresh syringe ran at 0.50 duty for six days;
  the used one failed at 0.50, 0.60 and 0.70 but moves by hand. The demand grew past what an N20 at 30 rpm
  and 12 V delivers at 0.70 duty, and stayed below hand force.
- **Three stalls, two mechanisms.** Column-run-1's two stalls were the crank camming off the motor shaft, and
  reactor-run-1 had two motor failures, one shorting and smoking at 12 V. This stall is different: the motor
  is commanded correctly and hand force moves the syringe, so nothing is seized; the drive is out-matched by
  a stiffening load. Keep the two mechanisms distinct in the write-up.

## Reassembly repeatability, 12-18/19

Five complete rebuilds of the fluid and optical chain, **plain DI water** in the beaker throughout, nothing
cleaned between rounds. The absolute level is therefore not comparable with the bench series' blank, which
was quarter-strength BG-11 at 868.23; what this test measures is the spread across rebuilds of one liquid.
For reference the mean here, 857.4, sits about 9 counts below the 12-16 DI clear of 866.6 through the
freshly cleaned line, which is inside the 13.2-count rebuild range. The rig was stopped for each rebuild and restarted for five or six bursts. Data in
`rig-data/algae-run-2-reassembly/`; rounds split on the `start` and `stop` events. Regenerate with
`figures/reassembly.py`.

| Round | Bursts used | Clear | Within-round sd | Air | `vcc_mv` |
| ---: | ---: | ---: | ---: | ---: | ---: |
| 1 | 5 | 865.00 | 0.30 | 466.2 | 4855 |
| 2 | 3 | 851.81 | 0.47 | 458.3 | 4876 |
| 3 | 5 | 858.56 | 0.56 | 459.8 | 4876 |
| 4 | 3 | 855.50 | 1.07 | 466.2 | 4876 |
| 5 | 5 | 855.88 | 0.83 | 470.5 | 4876 |

- **Spread across rebuilds: sd 4.91 counts, 0.57 % of the clear; range 13.2 counts, 1.54 %.**
- **It is the rebuild, not noise.** Within a round the sensor repeats to 0.65 counts, so the scatter between
  rounds is about 8 times the measurement noise.
- **Robust to how bursts are selected:** 0.54 % keeping every `ok` burst, 0.57 % rejecting those with a
  plateau sd above 8, 0.57 % above 3. The noisy bursts sit at the same level as the clean ones in their
  round.
- **Not a supply artefact.** Round 1 ran at 4855 mV against 4876 for the rest; 21 mV less would make it read
  about 0.8 counts *lower*, and it is the highest of the five.
- **Air varies too, but not in step** (466.2, 458.3, 459.8, 466.3, 470.5): a 12.2-count spread against the
  clear's 13.2, but the correlation between the round medians is only 0.30. *Corrected 12-19; an earlier
  version of this entry read the air as moving with the clear and took that as evidence the whole path
  shifts. It is not evidence either way.* Air is far noisier than the clear — within a round its sd is
  3.5 counts against 0.65 for the clear, so the standard error on a five-burst air median is about 1.6 —
  and with five rounds that neither supports nor rules out a common geometry term.
- **What a rebuild costs if the clear is not remeasured:**

  | OD | Error from one sd of rebuild |
  | ---: | ---: |
  | 0.3 | ±24 % |
  | 1.0 | ±4.7 % |
  | 2.0 | ±1.8 % |
  | 3.0 | ±1.0 % |

### What this settles

1. **A calibration survives cleaning above about OD 1**, at a few per cent, with the rebuild term stated
   rather than assumed. That is the scope of the calibrate-once claim.
2. **Rebuilding does not explain the bench-to-run gap.** It contributes 1–5 % at the ODs in question while
   the gap is 20–40 %, so the growth-phase effect above is the dominant term.
3. **It compounds the low-OD floor.** Below about OD 0.5 a rebuild alone can swamp the measurement, on top
   of the resolution floor of about OD 0.3.
4. **Procedure: re-blank after cleaning, do not recalibrate.** A two-minute blank through the rebuilt line
   removes the rebuild term entirely, and the rig measures its own clear. This is the mitigation the paper
   should give.

### Caveats

- **One operator, one session, one assembly, five rebuilds.** The syringe degraded during the test — rounds
  4 and 5 produced the rejected bursts — so the within-round noise grew, though the between-round spread
  did not depend on it.
- **Five rebuilds give a loose sd.** The 95 % interval on 4.91 counts is 2.9–14.1 counts (chi-square, 4 df).
  So "a few per cent above about OD 1" holds at one sd; at the worst pair actually seen, the 13.2-count
  range, the cost is about ±12 % at OD 1.0, ±5 % at OD 2.0 and ±3 % at OD 3.0, which puts that line nearer
  OD 2. Re-blanking removes the term either way, and conclusion 2 holds at the worst case too: 5–13 % at
  OD 1–2 against a bench-to-run gap of 20–40 %.
- **The OD costs are computed with the bench curve** (5.751 A^0.715). A run's own fit has a lower exponent,
  which moves the percentages slightly without changing the conclusion.
- **Checked independently:** re-picking the raw stream with the old
  466 ± 60 config gives the same verdicts and levels within 0.07 counts, so the result does not depend on
  the picking band.

## Syringe plunger force, 12-19

Measured by hand: the syringe pressed plunger-down onto a Sartorius scale with progressively more force
until it began to move, then held at that speed for the full stroke. Static is the breakaway reading,
dynamic the range held through the stroke. Five replicates per unit. Readings in
`syringe-forces-2026-12-19.csv`.

Recorded by hand, so these are approximate magnitudes for comparing new against worn against fouled, not
calibrated forces. New syringes were drawn and flushed with DI. Used ones were tested straight after use or
kept in sealed bags to hold their state. Rows marked cleaned were drawn and flushed with DI and wiped with
Kimwipes and gloved fingers — no soap, solvent or detergent.

| Unit | Exposure | Static, g | Dynamic, g | Against new |
| --- | --- | ---: | ---: | ---: |
| New, two units | – | 138 ± 11 | 92–119 | 1.0 |
| Column-run-1, as used | 856 bursts, about 3700-4200 crank turns, 8.3 days | 382 ± 13 | 338–358 | **2.8 ×** |
| Column-run-1, cleaned | | 258 ± 16 | 245–259 | 1.9 × |
| Bench refit, as used | about 2 days of bench work | 366 ± 20 | 262–300 | 2.7 × |
| Bench refit, cleaned | | 296 ± 10 | 203–231 | 2.1 × |
| Column-run-2, as used | 1396 bursts, about 6600 crank turns, 15 days | **1575 ± 109** | 990–1120 | **11.4 ×** |
| Column-run-2, cleaned | | 1432 ± 71 | 960–1080 | 10.4 × |

- **Wear looks faster than proportional, but two syringes cannot give a rate.** Column-run-2 saw 1.6 times
  the crank turns of column-run-1 and 1.8 times the days, and measures 4 times the force. Suggestive only:
  the two differ in more than use — column-run-1's was never rinsed, column-run-2's had a soapy wash part
  way through and ran in a different culture for longer.
  *A burst is not a stroke.* Each 18.5 s burst averages 4.7 crank turns in column-run-2 and 4.9 in
  column-run-1, counted from the air-to-liquid crossings (`figures/crank_period.py`). So the turn counts
  are about **6600** against 1396 bursts, and **3700 to 4200** against 856 — the range depending on whether
  the partial moves after the 11-15 stall are counted, since the crank was camming off the shaft by then.
  The 1.6 × ratio survives because turns per burst were close between the runs. Note that
  `crank_period.py`'s bands are set for column-run-2, whose air sits near 420; column-run-1's air is near
  471, so its turn counts need the bands widened.
- **Cleaning recovers less as exposure grows.** A wipe-down gives back 32 % on column-run-1 and 19 % on the
  bench refit, but only 9 % on column-run-2, which stays above 10 × new. Read with the same caution: the
  column-run-2 "as used" state already includes the soapy wash of 12-16, so its 9 % is a second cleaning,
  not a first. The pattern still matches the bench behaviour — the 12-16 wash did not keep that syringe
  running, and reactor-run-1's rinse bought three days.
- **It brackets the drive.** The bench refit at 366 g ran at throttle 0.8–0.95 for days; column-run-2's at
  1575 g stalled at 0.8 and again at 1.0. So the actuator delivers somewhere between those two, and the
  design margin on a new syringe at 138 g is comfortable while a 15-day-old one is past the limit.
- **Corrections:** two readings were transcription errors and are corrected in the CSV with a note on each —
  column-run-2 replicate 3 dynamic upper from 110 to 1100, and column-run-1 replicate 5 from 250 to 350.
  Every other triple obeys static > dynamic upper > dynamic lower. One marginal value is left as recorded:
  column-run-1 cleaned replicate 3 has static 235 against a dynamic lower of 240, within the hand method's
  resolution.
- **Future work:** what the actuator can actually deliver through the crank, in the same units, which would
  turn the bracket above into a design margin. Grams on a scale are not the axial force the crank applies.
  Out of scope for this revision.

