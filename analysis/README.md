# Analysis

Figures and numbers for the sampler paper, from the bench data in `../data/bench/`. Everything here reads only from
this repository.

```sh
uv venv analysis/.venv && VIRTUAL_ENV=analysis/.venv uv pip install -r analysis/requirements.txt
cd analysis
.venv/bin/python -m unittest test_data   # the loader's numbers, pinned
.venv/bin/python figures.py              # the three Validation figures
.venv/bin/python calibration.py          # accuracy, the October transfer test, the error budget
.venv/bin/python supply_step.py          # the lamp step against the supply
.venv/bin/python fouling.py              # the air reading as a fouling correction
.venv/bin/python extras.py               # one stroke, a stall, the December series, reassembly, syringe force
```

| Script | What it produces |
| --- | --- |
| `data.py` | Every dataset with its rules in one place (below) |
| `figures.py` | `figures/growth_run1`, `growth_run2`, `calibration_in_run` (PNG and PDF) |
| `calibration.py` | Accuracy by OD, the October transfer test, the error budget; `figures/october_transfer` |
| `supply_step.py` | Test 2; `figures/supply_step` |
| `fouling.py` | Test 1; `figures/fouling` |
| `extras.py` | `figures/stroke`, `burst_stall`, `december`, `reassembly`, `syringe` (below) |

## Other figures

Conventions across the figures: blue circles are column-run-1 and orange squares column-run-2, and those colours mean
nothing else; a hollow marker is a draw not in the calibration; aqua marks the rows the rig's picker keeps as culture;
grey and black are everything else; lamp-off periods are shaded and power cuts hatched; errors are
(fit − Cary) / Cary. Each figure's description below is its caption draft.

- **`stroke`**: one burst of column-run-2 (12-06 02:46), whole and one stroke of it, with the rows the rig's picker
  keeps (`rig/pi/rig.py`, column-run-2's analysis settings). In one stroke the tube holds air, the draw brings the
  meniscus past the beam, culture stands in the beam, and the return empties it. The burst was chosen from the four
  best by a fixed score (`extras.stroke_candidates`: regular stroke periods and rows near the air and culture levels)
  as the most regular by eye. The grey band is the picker's air window (370-470). The air level here is 421, half the
  clear water's 843.
- **`burst_stall`**: column-run-1's normal burst at 11-10 09:04 (`ok`) beside the first burst after the stall,
  11-15 08:34, which swings by less than 100 counts and reads `no_motion`.
- **`december`**: the 12-16/17 bench series through column-run-2's cleaned line: its power law (OD = 5.75 A^0.71), the
  residuals (−16 to +11 %), and the step per mV from its eight lamp flips against attenuation.
- **`reassembly`**: the DI clear reading through five rebuilds of the line: each burst, each rebuild's median, and the
  mean ± 1 sd of the medians (857.4 ± 4.9 counts).
- **`syringe`**: breakaway and glide force (gf, log scale) for two new syringes and for used and wiped ones, five
  presses each, pressed by hand onto a scale. "Bench refit" is the syringe used through the 12-16 to 12-19 bench work.

## Rules

- **Pairing.** A Cary draw's sensor value is the mean of the `ok` bursts within 16 min of it, not counting a burst on
  the other side of a DI top-up (column-run-1: 11-09 19:38, 11-11 21:54, 11-14 00:26) or a lamp switch.
- **Lamp switches** come from the bursts' supply (`data.lamp_switches`): a change of more than 100 mV between bursts that
  holds for the next one, a rise for on and a fall for off. A fixed threshold doesn't work, because after the 11-14 USB
  bump column-run-1's whole supply sat about 150 mV lower. A lamp-off inside a gap in the data is put at the gap's start,
  since the power cuts took the lamp down.
- **Lamp-on draws.** No draw taken within 90 min after the lamp came on is used, in either run. That is the rule the
  run-2 plan set (`../data/bench/2026-11-30/notes.md`, "Cary samples to 12-06"); column-run-1 had marked three such draws
  by hand and missed 11-08 10:55 and 11-14 09:31. Column-run-2's start sample, 28 min after the lamp came on at
  inoculation, falls under it too.
- **Other draws left out:** those the run records mark (column-run-1: a pair 8 % apart, a shifted Cary blank;
  column-run-2: two flagged for redo, the 0.0339 read that was a different sample, the undiluted 12-01 22:46 read whose
  1:1 read is used, the read after the 12-16 cleaning). Column-run-2's 12-12 15:50 draw, read at two dilutions, counts
  once, as the notes average it. Its start sample (11-30 22:35, OD 0.307) is in `cary-od750.csv` from the run record.
- **Basis.** Readings as logged, against each run's measured lamp-off DI clear: 854.1 (column-run-1) and 843.4
  (column-run-2).

After the rules, column-run-1 keeps 10 of its 17 paired draws, and column-run-2 keeps 20 of the 29 draws taken from
inoculation to the end of the run; two of those 29 fall in the power cuts, with no burst near them.

## Accuracy, calibrated in place

Neither run was calibrated with a dilution series through its own sampler before inoculation. The calibration that
matches the build is each run's power law fitted on its own draws: column-run-1 OD = 3.860 A^0.609, column-run-2
OD = 4.443 A^0.738, with A = −ln(reading / clear). The table predicts each draw with itself left out of the fit
(`calibration.py`). That is cross-validation on the run's own draws, not a test against an independent calibration:

| Cary OD750 | Column-run-1 | Column-run-2 |
| --- | --- | --- |
| below 0.6 | – | median 23.5 %, worst −35 % (3) |
| 0.6-1 | 1.4 %, worst +3 % (2) | 8.7 %, worst +13 % (2) |
| 1-2 | 2.1 %, worst +7 % (6) | 12.0 %, worst +21 % (4) |
| 2 and above | 1.4 %, worst −2 % (2) | 4.3 %, worst −11 % (11) |
| all | 2.1 % | 6.7 % |

At OD 0.3 the culture reads about 13 (column-run-1) and 22 (column-run-2) counts below the clear on these fits, against
a burst-to-burst scatter of 2.4 and 1.2 counts. Column-run-2's seven draws below OD 1.3 scatter from −35 % to +24 %.
The run record noted on 12-01 that the reading rises about 10 counts in the dark overnight, which the Cary doesn't see;
these seven draws don't show a consistent morning or evening sign, so its share of the scatter isn't established.

## Tests decided before running them

I set these tests and their criteria before running them, and recorded the outcome under each whichever way it went.

### 1. Can the air reading correct fouling?

In column-run-2 the FEP tube fouled from about 12-06. The air level fell with it, and at the end the air level's
fall predicted the fouled line's DI clear within +1.9 % (one point: 796.5 predicted, 781.9 measured, lamp off).

- **Test.** Scale the clear reference by the air level, matched by lamp state: clear(t) = 843.4 × air(t) / air(12-01
  to 12-05). Apply the October curve to every draw with the corrected clear and with the fixed one, and compare the
  errors after 12-06, where the fouling is.
- **Supports** "the air reading tracks the fouling": the corrected errors after 12-06 are smaller in median and in
  spread than the uncorrected ones, and the draws before 12-06 barely move.
- **Counts against it:** the correction leaves the late errors as large or makes them larger, or the day-to-day air
  scatter is as large as the correction itself.
- **What it can't separate.** The late draws are also in the culture's late growth phase, where attenuation per OD
  falls. Fouling raises the attenuation and growth phase lowers it, so the two pull in opposite directions.

**Outcome (`fouling.py`).** It counts against the correction. After 12-06 the fixed clear gives the October curve a
median error of 3.5 % (−8 to +11 %); scaling the clear by the air factor (0.939-0.978) gives 7.1 % (−13 to +5 %).
Before 12-06, where there is no film, the factor scatters 0.98-1.01 and moves single draws by up to 44 points (12-01
22:46, +17.7 % to −26.3 %), so day-to-day air noise is as large as the effect it would correct. The air reading stays a
fouling monitor: its fall predicts the fouled line's DI clear within 1.9 % (factor 0.944, lamp off).

### 2. Is the lamp step the supply, and can the logged supply remove it?

The lamp shared the USB supply that is also the Nano's ADC reference. A head in DI stepped at every lamp switch in
proportion to the supply step (about 0.04 counts/mV).

- **Test.** For each lamp switch in both runs, fit a straight line to the four bursts on each side and take the jump
  at the switch. Regress the jump on the supply step, measured as each burst's mean `vcc_mv` from the raw logs, and
  on the reading. Correct every burst to the lamp-off supply with that model and recompute the switch jumps.
- **Supports** "the step is electrical": the jump scales with the supply step at each reading, and after correction
  at least 90 % of switch jumps fall within twice the burst-to-burst scatter, while slow day/night changes, which
  would be biology, remain.
- **Counts against it:** jumps that don't scale with the supply step, or that remain after correction. That would
  reopen a light or temperature path.

**Outcome (`supply_step.py`).** The jump follows the supply's direction at all 43 steps, at the same rate in both runs:
+0.084 counts/mV in column-run-1 (15 steps) and +0.081 in column-run-2 (28). Correcting with a model fitted to those
steps cuts the median jump from 12.7 to 2.0 counts and from 11.6 to 1.9. The 90 % criterion fails: 67 % and 57 % of
corrected jumps fall within twice the burst-to-burst scatter. The criterion doesn't separate a good correction from a
poor one: each jump is the difference of two four-burst lines extrapolated to the switch, so its own error is about 1.45
times the burst scatter, and the control head A1, in DI in its own sealed case on the same Nano, which steps at +0.036
counts/mV and corrects with no bias (median +0.11 after a rise, −0.31 after a fall), reaches only 7 of 15 on it. What
remains in the culture head is about +2.5 counts after the lamp comes on in both runs, and +1.3 after it goes off in
column-run-2 (−0.2 in column-run-1); the control head doesn't show it. On column-run-2's own fit, 2 counts is about
0.5 % of OD at 2.9, 1.5 % at 1 and 7 % at 0.3. Its cause is open.

The light path was ruled out before this analysis: the step persisted when the sampler case was reprinted in black, and
A1 steps in a light-tight case (`../data/bench/2026-11-30/notes.md`, "The lamp step is the shared supply").

**Basis.** I also referred every reading to one supply, at the rate the 12-16/17 bench series' deliberate lamp flips
measured in column-run-2's own line: 0.019 counts/mV near clear, rising to 0.07-0.08 in dense culture
(`data.bench_flips()`). It made the in-run calibrations worse, so it isn't applied; `Draw.A_c` keeps it as a
sensitivity, and the coupling is reported as a property of the head on a shared supply.

### 3. Calibration across growth phase, and the error budget

- **Test.** For each draw in both runs, the ratio of its attenuation to the October curve's attenuation at the same OD,
  against days since inoculation (column-run-2) or since the growth test began (column-run-1), and against OD.
  Separately, an error budget at OD 0.3, 1 and 2 from: reading noise, the clear reference (rebuild spread, supply), the
  Cary reference, and the choice of curve.
- **Supports** "a growing-culture series calibrates a run, with an error that grows as the culture ages": the ratio
  stays near 1 through growth in both runs and falls on the plateau, and the budget's total matches the observed
  errors.
- **Counts against it:** the ratio drifts from the start of growth, or the runs disagree in direction, or the
  observed errors are larger than the budget explains, which would mean an error source I haven't named.

**Outcome (`calibration.py`).** It counts against the claim as worded. Column-run-1's ratio is 0.95, 0.98 and 1.07 by
thirds of the run; column-run-2's is 1.34, 1.14 and 0.96. The within-run budget is 13 % at OD 0.3, 2.3 % at OD 1 and
0.9 % at OD 2, and the October curve's error on column-run-2 is larger (median 7.2 %, rms 15.6 %), so something
unbudgeted is there; its cause isn't established here. The test compares two builds months apart, a case and
tube read on the bench in October against each run's own sampler, so it measures how far a calibration carries between
builds, not the sampler's accuracy.

## Comparisons across the 12-16 cleaning

Cleaning column-run-2's line also took the tube out of the case and refitted it, so a comparison across it mixes
removing the film with a change of geometry. Those comparisons stay withdrawn, as in the run record. The December bench
series calibrates the sampler as rebuilt after that cleaning, not the build that ran column-run-2.
