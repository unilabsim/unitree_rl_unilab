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
            "pyramid_slope": pyramid_slope(
                proportion=1.0, slope_range=(0.3, 0.3), border_width=0.3
            )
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


__all__ = [
    "G1FlatTerrainCfg",
    "G1FlatEvalTerrainCfg",
    "G1RoughTerrainCfg",
    "G1SlopeEvalTerrainCfg",
    "G1SlopeInvEvalTerrainCfg",
]
