"""Synthetic microfluidic time-lapse with known ground truth.

Cells are disks that move in a channel: a steady flow along x (the flow speed) plus a
random walk (the motility). Frames are rendered as images with Gaussian noise. Because
the true positions are known, the tracker can be scored exactly.
"""

from dataclasses import dataclass

import numpy as np


@dataclass
class Scene:
    frames: np.ndarray       # (T, H, W) float images
    positions: list          # per frame: (n_t, 2) array of true (y, x) centres
    track_ids: list          # per frame: (n_t,) array of true track identifiers


def render_disk(img: np.ndarray, y: float, x: float, radius: float, value: float) -> None:
    h, w = img.shape
    y0, y1 = max(int(y - radius - 1), 0), min(int(y + radius + 2), h)
    x0, x1 = max(int(x - radius - 1), 0), min(int(x + radius + 2), w)
    if y0 >= y1 or x0 >= x1:
        return
    yy, xx = np.mgrid[y0:y1, x0:x1]
    mask = (yy - y) ** 2 + (xx - x) ** 2 <= radius ** 2
    img[y0:y1, x0:x1][mask] = value


def make_scene(n_frames: int = 60, n_cells: int = 25, flow: float = 1.0,
               motility: float = 0.6, size: int = 256, radius: float = 4.0,
               noise: float = 0.08, seed: int = 0) -> Scene:
    """flow: px per frame along x. motility: std of the random step per frame, in px."""
    rng = np.random.default_rng(seed)
    y = rng.uniform(radius + 4, size - radius - 4, n_cells)
    x = rng.uniform(radius + 4, size - radius - 4, n_cells)
    frames, positions, ids = [], [], []
    for t in range(n_frames):
        img = np.zeros((size, size))
        for cy, cx in zip(y, x):
            render_disk(img, cy, cx, radius, 1.0)
        img = img + noise * rng.standard_normal((size, size))
        frames.append(img)
        positions.append(np.stack([y.copy(), x.copy()], axis=1))
        ids.append(np.arange(n_cells))
        # update: flow along x (wrap around, so cell count stays constant), plus random walk
        y = y + motility * rng.standard_normal(n_cells)
        x = (x + flow + motility * rng.standard_normal(n_cells)) % size
        y = np.clip(y, radius + 2, size - radius - 2)
    return Scene(frames=np.array(frames), positions=positions, track_ids=ids)
