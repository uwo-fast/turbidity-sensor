#!/usr/bin/env python3
"""Re-pick every burst of column-run-2 from the raw logs, with the config the rig ended on.

Writes ../rig-data/picked-algae-run-2.csv. Standard library only.

    python3 repick.py

The picker is rig/pi/pick_samples.py, unchanged. The config is pick-analysis.toml beside this
script, NOT the as-run rig.toml: the rig ended on air 420 +/- 40, which was narrowed on 12-14 so
the live picks would keep working as the culture darkened, and that band mis-picks the early run,
where wet air reached 455-462. On 12-04 it takes air as sample (14:16 reads 484 instead of 731,
15:31 reads 656 instead of 734). The analysis uses 420 +/- 50 for every day, which picks the whole
run, including the late nights, within 0.75 counts of the narrower band.

`aborted` is a link-loss condition the picker does not model, so the three aborted bursts come
back as `ok` here; take verdicts from summary.csv and levels from this file.
"""
import gzip
import pathlib
import shutil
import subprocess
import sys
import tempfile

HERE = pathlib.Path(__file__).resolve().parent
RIG = HERE.parents[3] / "rig" / "pi" / "pick_samples.py"
DATA = HERE.parent / "rig-data" / "algae-run-2"
OUT = HERE.parent / "rig-data" / "picked-algae-run-2.csv"


def main():
    config = HERE / "pick-analysis.toml"
    raws = sorted(DATA.glob("raw-*.csv.gz"))
    if not raws:
        sys.exit(f"no raw logs under {DATA}")
    rows, header = [], None
    with tempfile.TemporaryDirectory() as tmp:
        for gz in raws:
            plain = pathlib.Path(tmp) / gz.stem
            with gzip.open(gz, "rb") as src, open(plain, "wb") as dst:
                shutil.copyfileobj(src, dst)
            out = subprocess.run(
                [sys.executable, "-I", str(RIG), "--config", str(config), str(plain)],
                check=True, capture_output=True, text=True,
            ).stdout.splitlines()
            header = out[0]
            rows.extend(out[1:])
    OUT.write_text("\n".join([header] + rows) + "\n")
    print(f"{len(rows)} bursts -> {OUT.relative_to(HERE.parents[3])}")


if __name__ == "__main__":
    main()
