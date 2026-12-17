"""G1 procedural rough task terms."""

from .curriculum import TerrainLevelsVel
from .task_terms import (
    HipContactPenalty,
    HipContactTermination,
    StandStillPenalty,
    TerrainBaseHeight,
    TerrainBaseHeightBelowMinimum,
    TerrainFootClearance,
)
from .terrain import G1FlatTerrainCfg, G1RoughTerrainCfg

__all__ = [
    "G1FlatTerrainCfg",
    "G1RoughTerrainCfg",
    "HipContactPenalty",
    "HipContactTermination",
    "StandStillPenalty",
    "TerrainBaseHeight",
    "TerrainBaseHeightBelowMinimum",
    "TerrainFootClearance",
    "TerrainLevelsVel",
]
