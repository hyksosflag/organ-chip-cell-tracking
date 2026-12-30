"""Count and track synthetic cells across flow speeds; compare with ground truth.

For each flow speed, the script reports:
- detection: per-frame count error and F1 (a detection matches a true cell within 4 px)
- linking: fraction of true consecutive pairs that the tracker linked to the same track
- speed: mean displacement per frame, estimated vs true

Writes results/tracking_summary.csv and results/tracking.png.

Usage:
    python run_tracking.py              # 3 flow speeds, 3 seeds each, about a minute
    python run_tracking.py --seeds 1    # quick check
"""

import argparse
import csv
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from scipy.optimize import linear_sum_assignment

from src.synthetic import make_scene
from src.tracking import track

FLOWS = [0.0, 1.0, 2.0]
MATCH_PX = 4.0


def detection_f1(true_pts: np.ndarray, det_pts: np.ndarray) -> tuple[float, int]:
    """F1 and count error for one frame, with optimal one-to-one matching."""
    if len(true_pts) == 0 or len(det_pts) == 0:
        tp = 0
    else:
        d = np.linalg.norm(true_pts[:, None, :] - det_pts[None, :, :], axis=2)
        rows, cols = linear_sum_assignment(d)
        tp = int(np.sum(d[rows, cols] <= MATCH_PX))
    fp = len(det_pts) - tp
    fn = len(true_pts) - tp
    f1 = 2 * tp / (2 * tp + fp + fn) if (2 * tp + fp + fn) else 1.0
    return f1, len(det_pts) - len(true_pts)


def run_one(flow: float, seed: int) -> dict:
    scene = make_scene(flow=flow, seed=seed)
    tracks = track(scene.frames)

    f1s, count_errs = [], []
    for t, (dets, _) in enumerate(tracks):
        f1, ce = detection_f1(scene.positions[t], dets)
        f1s.append(f1)
        count_errs.append(ce)

    # linking accuracy: for each true consecutive pair, did the tracker link the same ids?
    good, total = 0, 0
    for t in range(1, len(tracks)):
        dets_p, ids_p = tracks[t - 1]
        dets_n, ids_n = tracks[t]
        for j, (pos, tid) in enumerate(zip(dets_n, ids_n)):
            # nearest true cell in frame t, and its true frame t-1 position
            tp_now = scene.positions[t]
            k = np.argmin(np.linalg.norm(tp_now - pos, axis=1))
            if np.linalg.norm(tp_now[k] - pos) > MATCH_PX:
                continue
            total += 1
            prev_pos = scene.positions[t - 1][k]
            i = np.argmin(np.linalg.norm(dets_p - prev_pos, axis=1)) if len(dets_p) else None
            if i is not None and np.linalg.norm(dets_p[i] - prev_pos) <= MATCH_PX and ids_p[i] == tid:
                good += 1
    link_acc = good / total if total else float("nan")

    # true step per cell; x wraps around the image (period 256), so use the shortest distance
    def wrapped_step(a, b, size=256.0):
        d = a - b
        d[:, 1] = (d[:, 1] + size / 2) % size - size / 2
        return np.linalg.norm(d, axis=1)

    true_speed = np.mean([
        wrapped_step(scene.positions[t], scene.positions[t - 1]).mean()
        for t in range(1, len(scene.positions))
    ])

    # estimated motility: mean step of each track between consecutive frames (tracker output)
    steps = []
    for t in range(1, len(tracks)):
        dets_p, ids_p = tracks[t - 1]
        dets_n, ids_n = tracks[t]
        prev_by_id = {tid: dets_p[i] for i, tid in enumerate(ids_p)}
        for pos, tid in zip(dets_n, ids_n):
            if tid in prev_by_id:
                steps.append(np.linalg.norm(pos - prev_by_id[tid]))
    est_speed = float(np.mean(steps)) if steps else float("nan")

    return {
        "flow_px_per_frame": flow, "seed": seed,
        "mean_f1": float(np.mean(f1s)),
        "mean_abs_count_error": float(np.mean(np.abs(count_errs))),
        "linking_accuracy": float(link_acc),
        "true_mean_step_px": float(true_speed),
        "estimated_mean_step_px": est_speed,
    }


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--seeds", type=int, default=3)
    parser.add_argument("--out", type=Path, default=Path("results"))
    args = parser.parse_args()
    args.out.mkdir(parents=True, exist_ok=True)

    rows = [run_one(f, s) for f in FLOWS for s in range(args.seeds)]
    with (args.out / "tracking_summary.csv").open("w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
        w.writeheader()
        w.writerows(rows)

    true_s = np.array([r["true_mean_step_px"] for r in rows])
    est_s = np.array([r["estimated_mean_step_px"] for r in rows])
    flow_all = np.array([r["flow_px_per_frame"] for r in rows])
    f1_all = np.array([r["mean_f1"] for r in rows])
    link_all = np.array([r["linking_accuracy"] for r in rows])

    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(7.2, 3.6))
    ax1.scatter(true_s, est_s, s=16, alpha=0.75, edgecolor="none", color="#1f77b4")
    lim = [0, max(true_s.max(), est_s.max()) * 1.08]
    ax1.plot(lim, lim, ls="--", color="#6B6B6B", lw=1)
    ax1.set_xlim(lim)
    ax1.set_ylim(lim)
    ax1.set_aspect("equal")
    ax1.set_xlabel("true mean step (px per frame)")
    ax1.set_ylabel("estimated mean step (px per frame)")
    ax1.set_title("Motility recovery")

    ax2.scatter(flow_all - 0.07, f1_all, s=18, alpha=0.85, edgecolor="none",
                color="#1f77b4", label="detection F1")
    ax2.scatter(flow_all + 0.07, link_all, s=18, alpha=0.85, edgecolor="none",
                color="#ff7f0e", label="linking accuracy")
    ax2.set_xlim(-0.4, 2.4)
    ax2.set_ylim(0.88, 1.0)
    ax2.set_xticks(FLOWS)
    ax2.set_xlabel("flow (px per frame)")
    ax2.set_ylabel("score")
    ax2.set_title("Detection and linking")
    ax2.legend(frameon=False, loc="lower left")
    fig.tight_layout()
    fig.savefig(args.out / "tracking.png", dpi=150)
    for r in rows:
        print(r)
    print("Wrote results/tracking_summary.csv and tracking.png")


if __name__ == "__main__":
    main()
