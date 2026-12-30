# Report: cell detection and tracking in a synthetic microfluidic time-lapse

## Question

With a simple detection and linking pipeline, how accurately are cell count and motility recovered from a time-lapse, and does accuracy hold as flow speed increases?

## Method

- **Data (synthetic):** a 256 by 256 px channel with 25 disks of radius 4 px, 60 frames. Each cell takes a random step per frame (standard deviation 0.6 px in each direction) plus a steady flow along x. x wraps around the image edge. Gaussian noise (SD 0.08) is added to each frame.
- **Flows:** 0, 1 and 2 px per frame, three random seeds each (9 runs).
- **Detection:** 3 by 3 mean smoothing; threshold at the background median plus 4 robust standard deviations; connected components; centroids. Blobs under 8 pixels are dropped.
- **Linking:** greedy nearest neighbour, each detection links to the closest unused detection in the previous frame within 8 px. Unlinked detections start new tracks.
- **Scoring against ground truth:** detection F1 with one-to-one matching within 4 px; linking accuracy over true consecutive pairs; motility as the mean step per frame, for tracks and for the truth.

## Numbers (from `results/tracking_summary.csv`)

| Flow (px/frame) | Detection F1 (range over 3 seeds) | Linking accuracy (range) | True mean step (px) | Estimated mean step (px) |
|---|---|---|---|---|
| 0 | 0.90 to 0.98 | 0.976 to 0.991 | 0.73 to 0.74 | 0.79 to 0.81 |
| 1 | 0.91 to 0.98 | 0.973 to 0.987 | 1.20 to 1.21 | 1.24 to 1.26 |
| 2 | 0.91 to 0.98 | 0.969 to 0.983 | 2.09 to 2.11 | 2.08 to 2.14 |

Mean absolute count error per frame ranged from 0.35 to 2.7 cells across runs.

## Reading

- The estimated motility follows the true motility across the three flows. The largest gap is 0.07 px per frame.
- The estimate is slightly high at zero flow, by 0.055 to 0.07 px per frame. A likely cause is centroid noise, which adds a small apparent displacement to each cell; I did not test this.
- Detection F1 and linking accuracy do not fall as flow increases from 0 to 2 px per frame. At these speeds the cells move less than their radius per frame, so the nearest-neighbour link is almost always correct.
- One seed per flow has a larger count error (2.6 to 2.7 cells per frame). It is the same seed each time, so it reflects that particular random layout, not flow.

## Limits

- **Synthetic data only.** Real microscopy has cells of varying shape and brightness, out-of-focus blur, debris and dividing cells. The threshold and blob size were chosen for this simulation.
- **Wrap-around is not handled.** A cell that crosses the edge of the image and reappears on the other side gets a new track. The linking accuracy includes these failures, so it is slightly pessimistic. The true step is computed with the shortest distance across the wrap, so that wrap jumps do not inflate it.
- **Flow is small relative to cell size.** At 2 px per frame, cells move half their radius per frame. Faster flows, or cells that touch each other, would be harder and were not tested.
- **Nearest-neighbour linking is a baseline.** Tracking methods that use motion models or appearance do better on crowded scenes.
- **Nine runs** is a small check, not a benchmark. The ranges above are the honest uncertainty.

## Next step (if continued)

Run the same pipeline on a public time-lapse dataset with ground-truth tracks (for example the Cell Tracking Challenge) and report its accuracy there. Compare the linking step with a motion-model tracker.
