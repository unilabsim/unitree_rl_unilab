"""G1 procedural rough-terrain generator.

Mirrors mjlab's ``ROUGH_TERRAINS_CFG``: 10 difficulty rows x one column per
sub-terrain in curriculum mode, 8 m patches, 20 m flat border, seven terrain
types.
"""

from __future__ import annotations

from dataclasses import dataclass, field

from unilab.terrains import (
    SubTerrainCfg,
    TerrainGeneratorCfg,
    flat,
    pyramid_slope,
    pyramid_slope_inv,
    pyramid_stairs,
    pyramid_stairs_inv,
    random_rough,
    wave_terrain,
)


def _g1_rough_sub_terrains() -> dict[str, SubTerrainCfg]:
    return {
        "flat": flat(proportion=0.2),
        "pyramid_stairs": pyramid_stairs(
            proportion=0.2,
            step_height_range=(0.0, 0.1),
        ),
        "pyramid_stairs_inv": pyramid_stairs_inv(
            proportion=0.2,
            step_height_range=(0.0, 0.1),
        ),
        "pyramid_slope": pyramid_slope(
            proportion=0.1,
            slope_range=(0.0, 1.0),
            border_width=0.3,
        ),
        "pyramid_slope_inv": pyramid_slope_inv(
            proportion=0.1,
            slope_range=(0.0, 1.0),
            border_width=0.3,
        ),
        "random_rough": random_rough(
            proportion=0.1,
            noise_range=(0.0, 0.06),
            noise_step=0.01,
            border_width=0.3,
        ),
        "wave_terrain": wave_terrain(proportion=0.1, border_width=0.3),
    }


@dataclass(kw_only=True)
class G1RoughTerrainCfg(TerrainGeneratorCfg):
    """Seven-way mixed terrain for the G1 procedural rough task."""

    seed: int | None = 42
    curriculum: bool = True
    size: tuple[float, float] = (8.0, 8.0)
    # 0.05 m keeps the mjlab sub-terrain defaults (0.25 m border, 0.30 m step)
    # valid under UniSim's integer-multiple validation.
    horizontal_scale: float = 0.1
    vertical_scale: float = 0.005
    border_width: float = 20.0
    num_rows: int = 10
    num_cols: int = 20
    add_lights: bool = True
    sub_terrains: dict[str, SubTerrainCfg] = field(default_factory=_g1_rough_sub_terrains)


__all__ = ["G1RoughTerrainCfg"]


@dataclass(kw_only=True)
class G1FlatTerrainCfg(TerrainGeneratorCfg):
    """Flat-only debug terrain used to isolate terrain-induced instability."""

    seed: int | None = 42
    curriculum: bool = False
    size: tuple[float, float] = (8.0, 8.0)
    horizontal_scale: float = 0.1
    vertical_scale: float = 0.005
    border_width: float = 20.0
    num_rows: int = 1
    num_cols: int = 1
    add_lights: bool = True
    sub_terrains: dict[str, SubTerrainCfg] = field(
        default_factory=lambda: {"flat": flat(proportion=1.0)}
    )


@dataclass(kw_only=True)
class G1SlopeEvalTerrainCfg(TerrainGeneratorCfg):
    """Fixed-difficulty pyramid slope (0.30) for per-terrain evaluation video."""

    seed: int | None = 42
    curriculum: bool = True
    size: tuple[float, float] = (8.0, 8.0)
    horizontal_scale: float = 0.1
    vertical_scale: float = 0.005
    border_width: float = 20.0
    num_rows: int = 1
    num_cols: int = 32
    add_lights: bool = True
    sub_terrains: dict[str, SubTerrainCfg] = field(
        default_factory=lambda: {
            "pyramid_slope": pyramid_slope(proportion=1.0, slope_range=(0.3, 0.3), border_width=0.3)
        }
    )


@dataclass(kw_only=True)
class G1SlopeInvEvalTerrainCfg(TerrainGeneratorCfg):
    """Fixed-difficulty inverted pyramid slope (0.30) for eval video."""

    seed: int | None = 42
    curriculum: bool = True
    size: tuple[float, float] = (8.0, 8.0)
    horizontal_scale: float = 0.1
    vertical_scale: float = 0.005
    border_width: float = 20.0
    num_rows: int = 1
    num_cols: int = 32
    add_lights: bool = True
    sub_terrains: dict[str, SubTerrainCfg] = field(
        default_factory=lambda: {
            "pyramid_slope_inv": pyramid_slope_inv(
                proportion=1.0, slope_range=(0.3, 0.3), border_width=0.3
            )
        }
    )


@dataclass(kw_only=True)
class G1FlatEvalTerrainCfg(TerrainGeneratorCfg):
    """Flat terrain with 4 columns for per-terrain evaluation video."""

    seed: int | None = 42
    curriculum: bool = True
    size: tuple[float, float] = (8.0, 8.0)
    horizontal_scale: float = 0.1
    vertical_scale: float = 0.005
    border_width: float = 20.0
    num_rows: int = 1
    num_cols: int = 32
    add_lights: bool = True
    sub_terrains: dict[str, SubTerrainCfg] = field(
        default_factory=lambda: {"flat": flat(proportion=1.0)}
    )


@dataclass(kw_only=True)
class G1StairsEvalTerrainCfg(TerrainGeneratorCfg):
    """Fixed-difficulty pyramid stairs (step 0.03 m) for eval video."""

    seed: int | None = 42
    curriculum: bool = True
    size: tuple[float, float] = (8.0, 8.0)
    horizontal_scale: float = 0.1
    vertical_scale: float = 0.005
    border_width: float = 20.0
    num_rows: int = 1
    num_cols: int = 32
    add_lights: bool = True
    sub_terrains: dict[str, SubTerrainCfg] = field(
        default_factory=lambda: {
            "pyramid_stairs": pyramid_stairs(proportion=1.0, step_height_range=(0.03, 0.03))
        }
    )


@dataclass(kw_only=True)
class G1StairsInvEvalTerrainCfg(TerrainGeneratorCfg):
    """Fixed-difficulty inverted pyramid stairs (step 0.03 m) for eval video."""

    seed: int | None = 42
    curriculum: bool = True
    size: tuple[float, float] = (8.0, 8.0)
    horizontal_scale: float = 0.1
    vertical_scale: float = 0.005
    border_width: float = 20.0
    num_rows: int = 1
    num_cols: int = 32
    add_lights: bool = True
    sub_terrains: dict[str, SubTerrainCfg] = field(
        default_factory=lambda: {
            "pyramid_stairs_inv": pyramid_stairs_inv(proportion=1.0, step_height_range=(0.03, 0.03))
        }
    )


@dataclass(kw_only=True)
class G1RandomRoughEvalTerrainCfg(TerrainGeneratorCfg):
    """Fixed-difficulty random rough (noise 0.018 m) for eval video."""

    seed: int | None = 42
    curriculum: bool = True
    size: tuple[float, float] = (8.0, 8.0)
    horizontal_scale: float = 0.1
    vertical_scale: float = 0.005
    border_width: float = 20.0
    num_rows: int = 1
    num_cols: int = 32
    add_lights: bool = True
    sub_terrains: dict[str, SubTerrainCfg] = field(
        default_factory=lambda: {
            "random_rough": random_rough(
                proportion=1.0,
                noise_range=(0.018, 0.018),
                noise_step=0.01,
                border_width=0.3,
            )
        }
    )


@dataclass(kw_only=True)
class G1WaveEvalTerrainCfg(TerrainGeneratorCfg):
    """Fixed-difficulty wave terrain (amplitude 0.06 m) for eval video."""

    seed: int | None = 42
    curriculum: bool = True
    size: tuple[float, float] = (8.0, 8.0)
    horizontal_scale: float = 0.1
    vertical_scale: float = 0.005
    border_width: float = 20.0
    num_rows: int = 1
    num_cols: int = 32
    add_lights: bool = True
    sub_terrains: dict[str, SubTerrainCfg] = field(
        default_factory=lambda: {
            "wave_terrain": wave_terrain(
                proportion=1.0, amplitude_range=(0.06, 0.06), border_width=0.3
            )
        }
    )


@dataclass(kw_only=True)
class G1SlopeHighEvalTerrainCfg(TerrainGeneratorCfg):
    """Higher-difficulty pyramid slope (0.40) for eval video."""

    seed: int | None = 42
    curriculum: bool = True
    size: tuple[float, float] = (8.0, 8.0)
    horizontal_scale: float = 0.1
    vertical_scale: float = 0.005
    border_width: float = 20.0
    num_rows: int = 1
    num_cols: int = 32
    add_lights: bool = True
    sub_terrains: dict[str, SubTerrainCfg] = field(
        default_factory=lambda: {
            "pyramid_slope": pyramid_slope(
                proportion=1.0, slope_range=(0.55, 0.55), border_width=0.3
            )
        }
    )


@dataclass(kw_only=True)
class G1SlopeInvHighEvalTerrainCfg(TerrainGeneratorCfg):
    """Higher-difficulty inverted pyramid slope (0.40) for eval video."""

    seed: int | None = 42
    curriculum: bool = True
    size: tuple[float, float] = (8.0, 8.0)
    horizontal_scale: float = 0.1
    vertical_scale: float = 0.005
    border_width: float = 20.0
    num_rows: int = 1
    num_cols: int = 32
    add_lights: bool = True
    sub_terrains: dict[str, SubTerrainCfg] = field(
        default_factory=lambda: {
            "pyramid_slope_inv": pyramid_slope_inv(
                proportion=1.0, slope_range=(0.45, 0.45), border_width=0.3
            )
        }
    )


@dataclass(kw_only=True)
class G1StairsHighEvalTerrainCfg(TerrainGeneratorCfg):
    """Higher-difficulty pyramid stairs (step 0.05 m) for eval video."""

    seed: int | None = 42
    curriculum: bool = True
    size: tuple[float, float] = (8.0, 8.0)
    horizontal_scale: float = 0.1
    vertical_scale: float = 0.005
    border_width: float = 20.0
    num_rows: int = 1
    num_cols: int = 32
    add_lights: bool = True
    sub_terrains: dict[str, SubTerrainCfg] = field(
        default_factory=lambda: {
            "pyramid_stairs": pyramid_stairs(proportion=1.0, step_height_range=(0.06, 0.06))
        }
    )


@dataclass(kw_only=True)
class G1StairsInvHighEvalTerrainCfg(TerrainGeneratorCfg):
    """Higher-difficulty inverted pyramid stairs (step 0.05 m) for eval video."""

    seed: int | None = 42
    curriculum: bool = True
    size: tuple[float, float] = (8.0, 8.0)
    horizontal_scale: float = 0.1
    vertical_scale: float = 0.005
    border_width: float = 20.0
    num_rows: int = 1
    num_cols: int = 32
    add_lights: bool = True
    sub_terrains: dict[str, SubTerrainCfg] = field(
        default_factory=lambda: {
            "pyramid_stairs_inv": pyramid_stairs_inv(proportion=1.0, step_height_range=(0.06, 0.06))
        }
    )


@dataclass(kw_only=True)
class G1RandomRoughHighEvalTerrainCfg(TerrainGeneratorCfg):
    """Higher-difficulty random rough (noise 0.03 m) for eval video."""

    seed: int | None = 42
    curriculum: bool = True
    size: tuple[float, float] = (8.0, 8.0)
    horizontal_scale: float = 0.1
    vertical_scale: float = 0.005
    border_width: float = 20.0
    num_rows: int = 1
    num_cols: int = 32
    add_lights: bool = True
    sub_terrains: dict[str, SubTerrainCfg] = field(
        default_factory=lambda: {
            "random_rough": random_rough(
                proportion=1.0,
                noise_range=(0.04, 0.04),
                noise_step=0.01,
                border_width=0.3,
            )
        }
    )


@dataclass(kw_only=True)
class G1WaveHighEvalTerrainCfg(TerrainGeneratorCfg):
    """Higher-difficulty wave terrain (amplitude 0.10 m) for eval video."""

    seed: int | None = 42
    curriculum: bool = True
    size: tuple[float, float] = (8.0, 8.0)
    horizontal_scale: float = 0.1
    vertical_scale: float = 0.005
    border_width: float = 20.0
    num_rows: int = 1
    num_cols: int = 32
    add_lights: bool = True
    sub_terrains: dict[str, SubTerrainCfg] = field(
        default_factory=lambda: {
            "wave_terrain": wave_terrain(
                proportion=1.0, amplitude_range=(0.13, 0.13), border_width=0.3
            )
        }
    )


@dataclass(kw_only=True)
class G1Mjlab30SlopeEvalTerrainCfg(TerrainGeneratorCfg):
    """mjlab difficulty-0.30 pyramid slope (slope 0.21, platform 2.0, border 0.3)."""

    seed: int | None = 42
    curriculum: bool = True
    size: tuple[float, float] = (8.0, 8.0)
    horizontal_scale: float = 0.1
    vertical_scale: float = 0.005
    border_width: float = 20.0
    num_rows: int = 1
    num_cols: int = 32
    add_lights: bool = True
    sub_terrains: dict[str, SubTerrainCfg] = field(
        default_factory=lambda: {
            "pyramid_slope": pyramid_slope(
                proportion=1.0,
                slope_range=(0.21, 0.21),
                platform_width=2.0,
                border_width=0.3,
            )
        }
    )


@dataclass(kw_only=True)
class G1Mjlab30SlopeInvEvalTerrainCfg(TerrainGeneratorCfg):
    """mjlab difficulty-0.30 inverted slope (slope 0.21, platform 2.0, border 0.3)."""

    seed: int | None = 42
    curriculum: bool = True
    size: tuple[float, float] = (8.0, 8.0)
    horizontal_scale: float = 0.1
    vertical_scale: float = 0.005
    border_width: float = 20.0
    num_rows: int = 1
    num_cols: int = 32
    add_lights: bool = True
    sub_terrains: dict[str, SubTerrainCfg] = field(
        default_factory=lambda: {
            "pyramid_slope_inv": pyramid_slope_inv(
                proportion=1.0,
                slope_range=(0.21, 0.21),
                platform_width=2.0,
                border_width=0.3,
            )
        }
    )


@dataclass(kw_only=True)
class G1Mjlab30StairsEvalTerrainCfg(TerrainGeneratorCfg):
    """mjlab difficulty-0.30 stairs (step 0.06 m, width 0.3, platform 3.0, border 1.0)."""

    seed: int | None = 42
    curriculum: bool = True
    size: tuple[float, float] = (8.0, 8.0)
    horizontal_scale: float = 0.1
    vertical_scale: float = 0.005
    border_width: float = 20.0
    num_rows: int = 1
    num_cols: int = 32
    add_lights: bool = True
    sub_terrains: dict[str, SubTerrainCfg] = field(
        default_factory=lambda: {
            "pyramid_stairs": pyramid_stairs(
                proportion=1.0,
                step_height_range=(0.06, 0.06),
                step_width=0.3,
                platform_width=3.0,
                border_width=1.0,
            )
        }
    )


@dataclass(kw_only=True)
class G1Mjlab30StairsInvEvalTerrainCfg(TerrainGeneratorCfg):
    """mjlab difficulty-0.30 inverted stairs (step 0.06 m, width 0.3, platform 3.0)."""

    seed: int | None = 42
    curriculum: bool = True
    size: tuple[float, float] = (8.0, 8.0)
    horizontal_scale: float = 0.1
    vertical_scale: float = 0.005
    border_width: float = 20.0
    num_rows: int = 1
    num_cols: int = 32
    add_lights: bool = True
    sub_terrains: dict[str, SubTerrainCfg] = field(
        default_factory=lambda: {
            "pyramid_stairs_inv": pyramid_stairs_inv(
                proportion=1.0,
                step_height_range=(0.06, 0.06),
                step_width=0.3,
                platform_width=3.0,
                border_width=1.0,
            )
        }
    )


@dataclass(kw_only=True)
class G1Mjlab30RandomRoughEvalTerrainCfg(TerrainGeneratorCfg):
    """mjlab difficulty-0.30 random rough (noise 0.044 m, step 0.02, border 0.3)."""

    seed: int | None = 42
    curriculum: bool = True
    size: tuple[float, float] = (8.0, 8.0)
    horizontal_scale: float = 0.1
    vertical_scale: float = 0.005
    border_width: float = 20.0
    num_rows: int = 1
    num_cols: int = 32
    add_lights: bool = True
    sub_terrains: dict[str, SubTerrainCfg] = field(
        default_factory=lambda: {
            "random_rough": random_rough(
                proportion=1.0,
                noise_range=(0.044, 0.044),
                noise_step=0.02,
                border_width=0.3,
            )
        }
    )


@dataclass(kw_only=True)
class G1Mjlab30WaveEvalTerrainCfg(TerrainGeneratorCfg):
    """mjlab difficulty-0.30 wave (amplitude 0.06 m, 4 waves, border 0.3)."""

    seed: int | None = 42
    curriculum: bool = True
    size: tuple[float, float] = (8.0, 8.0)
    horizontal_scale: float = 0.1
    vertical_scale: float = 0.005
    border_width: float = 20.0
    num_rows: int = 1
    num_cols: int = 32
    add_lights: bool = True
    sub_terrains: dict[str, SubTerrainCfg] = field(
        default_factory=lambda: {
            "wave_terrain": wave_terrain(
                proportion=1.0,
                amplitude_range=(0.06, 0.06),
                num_waves=4,
                border_width=0.3,
            )
        }
    )


__all__ = [
    "EVAL_TERRAIN_CONFIGS",
    "G1FlatTerrainCfg",
    "G1Mjlab30SlopeEvalTerrainCfg",
    "G1Mjlab30SlopeInvEvalTerrainCfg",
    "G1Mjlab30StairsEvalTerrainCfg",
    "G1Mjlab30StairsInvEvalTerrainCfg",
    "G1Mjlab30RandomRoughEvalTerrainCfg",
    "G1Mjlab30WaveEvalTerrainCfg",
    "G1SlopeHighEvalTerrainCfg",
    "G1SlopeInvHighEvalTerrainCfg",
    "G1StairsHighEvalTerrainCfg",
    "G1StairsInvHighEvalTerrainCfg",
    "G1RandomRoughHighEvalTerrainCfg",
    "G1WaveHighEvalTerrainCfg",
    "G1StairsEvalTerrainCfg",
    "G1StairsInvEvalTerrainCfg",
    "G1RandomRoughEvalTerrainCfg",
    "G1WaveEvalTerrainCfg",
    "G1FlatEvalTerrainCfg",
    "G1RoughTerrainCfg",
    "G1SlopeEvalTerrainCfg",
    "G1SlopeInvEvalTerrainCfg",
]


# Stable order for per-terrain evaluation and recorded comparison videos.
EVAL_TERRAIN_CONFIGS: tuple[tuple[str, type[TerrainGeneratorCfg]], ...] = (
    ("flat", G1FlatEvalTerrainCfg),
    ("pyramid_slope", G1Mjlab30SlopeEvalTerrainCfg),
    ("pyramid_slope_inv", G1Mjlab30SlopeInvEvalTerrainCfg),
    ("pyramid_stairs", G1Mjlab30StairsEvalTerrainCfg),
    ("pyramid_stairs_inv", G1Mjlab30StairsInvEvalTerrainCfg),
    ("random_rough", G1Mjlab30RandomRoughEvalTerrainCfg),
    ("wave_terrain", G1Mjlab30WaveEvalTerrainCfg),
)
