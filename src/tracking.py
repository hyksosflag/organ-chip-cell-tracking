"""Segmentation (threshold + connected components) and nearest-neighbour linking.

Linking is greedy: each detection in frame t+1 links to the closest unlinked detection in
frame t within max_dist pixels. Crude but standard as a baseline; the report says so.
"""

import numpy as np
from scipy import ndimage


def smooth(img: np.ndarray, size: int = 3) -> np.ndarray:
    return ndimage.uniform_filter(img, size=size)


def detect(img: np.ndarray, k: float = 4.0, min_area: int = 8) -> np.ndarray:
    """Return (n, 2) centroids (y, x) of bright blobs. Threshold: background median + k * MAD."""
    s = smooth(img)
    med = np.median(s)
    mad = np.median(np.abs(s - med)) * 1.4826 + 1e-9
    mask = s > med + k * mad
    labels, n = ndimage.label(mask)
    if n == 0:
        return np.empty((0, 2))
    areas = ndimage.sum(mask, labels, index=np.arange(1, n + 1))
    keep = [i + 1 for i, a in enumerate(areas) if a >= min_area]
    if not keep:
        return np.empty((0, 2))
    centroids = np.array(ndimage.center_of_mass(mask, labels, keep))
    return centroids


def link(dets_prev: np.ndarray, ids_prev: np.ndarray, dets_next: np.ndarray,
         next_id: int, max_dist: float = 8.0):
    """Greedy nearest-neighbour linking. Returns (ids_next, next_id)."""
    ids_next = np.full(len(dets_next), -1, dtype=int)
    if len(dets_prev) == 0 or len(dets_next) == 0:
        for j in range(len(dets_next)):
            ids_next[j] = next_id
            next_id += 1
        return ids_next, next_id
    d = np.linalg.norm(dets_next[:, None, :] - dets_prev[None, :, :], axis=2)
    used_prev = set()
    order = np.dstack(np.unravel_index(np.argsort(d, axis=None), d.shape))[0]
    for j, i in order:
        if ids_next[j] != -1 or i in used_prev or d[j, i] > max_dist:
            continue
        ids_next[j] = ids_prev[i]
        used_prev.add(i)
    for j in range(len(dets_next)):
        if ids_next[j] == -1:
            ids_next[j] = next_id
            next_id += 1
    return ids_next, next_id


def track(frames: np.ndarray, max_dist: float = 8.0):
    """Return a list of (detections, ids) per frame."""
    out = []
    dets0 = detect(frames[0])
    ids0 = np.arange(len(dets0))
    out.append((dets0, ids0))
    next_id = len(dets0)
    for t in range(1, len(frames)):
        dets = detect(frames[t])
        ids, next_id = link(out[-1][0], out[-1][1], dets, next_id, max_dist)
        out.append((dets, ids))
    return out
