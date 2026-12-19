# Column-run-2 analysis

Every script here is standard library only and reads only from this repository, so the numbers in
`../notes.md` regenerate without anything outside it.

```sh
python3 repick.py          # raw logs -> ../rig-data/picked-algae-run-2.csv
python3 agreement_plot.py  # picks + Cary -> run2-vs-cary.svg
rsvg-convert run2-vs-cary.svg -o run2-vs-cary.png
python3 crank_period.py    # crank period per day, from the air-to-liquid crossings
python3 reassembly.py      # spread in the clear across five rebuilds
```

| Script | What it produces |
| --- | --- |
| `repick.py` | Re-picks all 1396 bursts with `rig/pi/pick_samples.py` and `pick-analysis.toml`, air 420 ± 50. Not the as-run `rig.toml`: that ends at ± 40, narrowed on 12-14 to keep the live picks working as the culture darkened, and it takes air as sample early in the run where wet air reached 455–462. `aborted` is a link-loss condition the picker does not model, so those three bursts come back `ok`; take verdicts from `summary.csv` and levels from the picks. |
| `agreement_plot.py` | Panel a, Cary OD750 against sampler attenuation for both column runs with their fits; panel b, growth over time on a log scale. Prints the run-2 fit. |
| `crank_period.py` | Median seconds per crank turn per day, the measurement behind the throttle ladder in `../notes.md`. |
| `reassembly.py` | Spread in the clear across the five rebuilds of the optical chain, with its robustness to the bad-draw threshold and what it costs in OD. |

Lamp state comes from each burst's mean `vcc_mv`: the lamp shares the USB supply with the Pi and
Nano, so the rail sits near 4860 mV with it on and 4700 mV off. The exclusions the scripts apply
(aborted bursts, the first burst after the 12-11 outage, flagged and excluded Cary rows, undiluted
reads above OD 0.3, the 12-16 post-cleaning draw) are listed in each file's docstring and justified
in `../notes.md`.

Column-run-1's equivalents are in `../../2026-11-05/figures/`, and `agreement_plot.py` reads its
`growth_test_cary.csv` and `growth_test_sensor.csv` directly for the comparison.

Not yet scripted: the 12-16 end-of-run DI clears and the bench dilution series
(`../rig-data/algae-run-2-end/`, `../rig-data/algae-run-2-bench/`). The bench series' own numbers are in
`../bench-dilution-2026-12-16.csv`.
