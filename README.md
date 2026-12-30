# Cell detection and tracking in a microfluidic time-lapse (synthetic)

A pipeline that detects and tracks cells in a time-lapse image of a microfluidic channel, and checks it against known ground truth. The data are **synthetic**: cells are disks moving with a flow and a random walk, rendered as noisy images. Because the true positions are known, detection and tracking can be scored exactly.

Built as a study project for a PhD application on organ-on-chip platforms. It shows the computational side of such a platform: quantifying cell counts and motility from images. It uses no real microscopy yet; applying it to a public dataset is the next step.

## Result

![Detection, linking and motility against ground truth](results/tracking.png)

Across three flow speeds and three random seeds, the tracker recovers the cell count and motility well, with the errors and limits described in [REPORT.md](REPORT.md).

## Setup

You need Python 3.10 or later.

```bash
python -m venv .venv
# Windows (PowerShell):
.venv\Scripts\Activate.ps1
# Windows (Git Bash) or macOS/Linux:
source .venv/Scripts/activate   # or: source .venv/bin/activate
pip install -r requirements.txt
```

If PowerShell refuses to run the activation script, run this once and try again:
`Set-ExecutionPolicy -Scope CurrentUser RemoteSigned`

## Run

```bash
python run_tracking.py              # 3 flow speeds x 3 seeds, a few seconds
python run_tracking.py --seeds 1    # quick check
pytest -q                           # tests
```

Output goes to `results/`: `tracking_summary.csv` (one row per simulated run) and `tracking.png`.

## Files

```
src/synthetic.py        synthetic channel with flowing, moving cells and known positions
src/tracking.py         detection (threshold, connected components) and greedy linking
run_tracking.py         runs the pipeline and scores it against ground truth
tests/test_tracking.py  sanity checks (a static cell is detected and keeps its id)
results/                output of the full run
REPORT.md               numbers, method, limits
requirements.txt        packages
UPLOAD.md               which files to upload to GitHub, in order
```

## What is measured

- **Detection:** F1 per frame, matching detections to true cells within 4 px, and the error in cell count.
- **Linking:** the fraction of true consecutive pairs that the tracker links to the same track.
- **Motility:** the mean step per frame, estimated from the tracks, compared with the true mean step.
