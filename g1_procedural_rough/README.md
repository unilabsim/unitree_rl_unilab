# G1 Procedural Rough (UniLab / mjwarp)

Task-only G1 29-DoF procedural rough velocity task for UniLab, aligned with
mjlab's `Mjlab-Velocity-Rough-Unitree-G1`.

- Terrain: 10x7 procedural grid (flat, stairs up/down, slope up/down, rough, wave)
- Height scan: 17x11 yaw-aligned `RayScan` through UniRay
- Curriculum: `terrain_levels_by_progress`
- Backend: `mjwarp` (MuJoCo-Warp GPU), with `mujoco` fallback
- Rewards: mjlab velocity/posture/foot semantics

## Run

```bash
uv run g1-proc-rough train --algo ppo --task g1_walk_procedural_rough --sim mjwarp
```

## Tuning update (2026-12-17): toe-tipping + terrain alignment

- **Toe-tipping fix**: `FootFlatStancePenalty` (stance-gated projected-gravity
  penalty on the sole) added to `base.yaml` with weight -1.0. Near-view
  comparison confirms flat-foot contact (see the H runs below).
- **Terrain alignment**: the earlier eval cfgs used this task's parameter
  ranges; mjlab's difficulty 0.30 maps differently. Added
  `G1Mjlab30*EvalTerrainCfg` with mjlab's exact 0.30 parameters:
  stairs step 0.06 m / width 0.3 / platform 3.0 / border 1.0; slope 0.21 /
  platform 2.0 / border 0.3; random_rough noise 0.044 m / step 0.02;
  wave amplitude 0.06 m / 4 waves.
- **Aligned eval (A2 model_31599, 96 rollouts, +0.6 m/s, 5 s, survive + >=2.4 m)**:

| terrain | difficulty (mjlab 0.30) | passed | mean progress |
|---|---|---:|---:|
| flat | - | 31/32 | 2.77 m |
| pyramid_slope | 0.21 | 32/32 | 2.79 m |
| pyramid_slope_inv | 0.21 | 31/32 | 2.88 m |
| pyramid_stairs | step 0.06 m | 31/32 | 2.83 m |
| pyramid_stairs_inv | step 0.06 m | 30/32 | 2.78 m |
| random_rough | noise 0.044 m | 31/32 | 2.69 m |
| wave_terrain | 0.06 m / 4 waves | 32/32 | 2.88 m |
| **total** | - | **218/224** | 224/224 survived |

  Reference (same protocol): mjlab tuned model_2249 = 209/224.
- **Tuning runs (4096 envs, 5k)**: H1 (penalty -1.0) and H3 (penalty -0.5),
  both past 2000 iters with level ~5.3; near-view videos show flat feet.
- **Training-side robustness**: see `patches/FINITE_VALIDATION_NONFATAL.md`.
