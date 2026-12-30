import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from src.synthetic import make_scene
from src.tracking import detect, link, track


def test_single_static_cell_is_detected_every_frame():
    scene = make_scene(n_frames=5, n_cells=1, flow=0.0, motility=0.0, noise=0.0, seed=3)
    for img in scene.frames:
        assert len(detect(img)) == 1


def test_static_cell_keeps_its_track_id():
    scene = make_scene(n_frames=6, n_cells=1, flow=0.0, motility=0.0, noise=0.0, seed=3)
    tracks = track(scene.frames)
    ids = [int(ids[0]) for _, ids in tracks if len(ids)]
    assert len(set(ids)) == 1


def test_link_starts_new_ids_when_nothing_is_close():
    prev = np.array([[10.0, 10.0]])
    nxt = np.array([[100.0, 100.0]])
    ids, next_id = link(prev, np.array([0]), nxt, next_id=1, max_dist=8.0)
    assert ids[0] == 1 and next_id == 2
