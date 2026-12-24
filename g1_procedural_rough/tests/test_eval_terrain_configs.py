"""Fixed-terrain evaluation configuration checks."""

from __future__ import annotations

import numpy as np
import pytest
from unisim.terrain.generator import TerrainGenerator

from g1_procedural_rough.tasks.g1_rough import EVAL_TERRAIN_CONFIGS


@pytest.mark.parametrize(
    ("label", "config_class"),
    EVAL_TERRAIN_CONFIGS,
    ids=[label for label, _ in EVAL_TERRAIN_CONFIGS],
)
def test_eval_terrain_config_generates_heightfield(label, config_class) -> None:
    terrain = TerrainGenerator(config_class()).generate()

    assert label
    assert terrain.heights_yx.ndim == 2
    assert terrain.heights_yx.size > 0
    assert np.isfinite(terrain.heights_yx).all()
