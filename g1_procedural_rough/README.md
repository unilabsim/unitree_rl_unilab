# G1 Procedural Rough (UniLab / mjwarp)

Task-only G1 29-DoF procedural rough velocity task for UniLab, aligned with
mjlab's `Mjlab-Velocity-Rough-Unitree-G1`.

- Terrain: 10x7 procedural grid (flat, stairs up/down, slope up/down, rough, wave)
- Height scan: 17x11 yaw-aligned `RayScan` through UniRay
- Curriculum: `terrain_levels_by_progress`
- Backend: `mjwarp` (MuJoCo-Warp GPU), with `mujoco` fallback
- Rewards: mjlab velocity/posture/foot semantics
- Rendering: the G1 Rough wrapper uses Uni-Perceptive's light-gray checker floor and matching skybox/headlight settings.

## Rendering parity with Uni-Perceptive

The task-specific `g1_procedural_rough.xml` wrapper keeps the shared G1 robot XML and adds the visual contract used by the [Uni-Perceptive navigation demo](https://github.com/unilabsim/Uni-Perceptive/blob/main/src/uniperceptive/assets/robots/g1/navigation_unitree/floor_entity.xml):

- skybox `rgb1=rgb2=(0.55, 0.55, 0.57)`
- ground checker `rgb1=(0.62, 0.62, 0.63)`, `rgb2=(0.49, 0.49, 0.51)`
- `texrepeat=(1.25, 1.25)` with zero reflectance
- matching headlight, haze, directional light, azimuth, and elevation

This wrapper is used by the generated MuJoCo hfield scene, so playback and recorded evaluation videos use the same floor appearance. The terrain heightfield and contact geometry are unchanged.

## Run

```bash
uv run g1-proc-rough train --algo ppo --task g1_walk_procedural_rough --sim mjwarp
```

## Seven-terrain evaluation

The evaluation uses the seven fixed `G1Mjlab30*EvalTerrainCfg` entries already
defined in the procedural terrain generator. Each run keeps the command at
`+0.6 m/s`, rolls out 500 control steps, and writes one clip per terrain. The
optional grid composition creates a single 4x2 MP4.

```bash
cd g1_procedural_rough
uv run python scripts/eval_seven_terrains.py \
  --load-run H6_5k_local \
  --checkpoint 4999 \
  --compose-grid
```

The generated heightfield is procedural, so evaluation does not add a
terrain-specific XML. It reuses the existing `g1_procedural_rough.xml` visual
wrapper and `g1_procedural_rough_task.xml` contact/keyframe fragment.

The clips are written to `eval_outputs/seven_terrains/`. The script removes the
previous playback file before each run and copies it only after the playback
process exits, which keeps clips from different terrain configurations from
being mixed.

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

## Fixed version (2026-12-18): H6 — default config

The task defaults now reproduce the fixed delivery version **H6** (no CLI
overrides needed):

- 4096 envs, 5000 iters, PPO + mjwarp, 50 Hz, headless (`training.no_play=true`)
- Foot stack: `foot_flat_stance` -2.0, `foot_full_contact` +1.0,
  `toe_up_stance` -2.0, `feet_phase.swing_height` 0.07,
  `foot_clearance.target_height` 0.08
- Trained in **2 h 21 min on one RTX 5090** (1.70 s/iter, ~57.8k transitions/s)

### CLI (default = H6)

```bash
cd g1_procedural_rough
MUJOCO_GL=egl HF_HUB_OFFLINE=1 TRANSFORMERS_OFFLINE=1 WANDB_MODE=disabled \
uv run g1-proc-rough train --algo ppo --task g1_walk_procedural_rough --sim mjwarp
```

Module form:

```bash
MUJOCO_GL=egl HF_HUB_OFFLINE=1 TRANSFORMERS_OFFLINE=1 WANDB_MODE=disabled \
PYTHONPATH=$PWD/src .venv/bin/python -m unilab.scripts.train_rsl_rl \
  --config-dir src/g1_procedural_rough/conf/ppo --config-name config \
  task=g1_walk_procedural_rough/mjwarp
```

### H6 results (7 terrains, mjlab difficulty 0.30, 32 rollouts each, +0.6 m/s, 5 s, survive + >=2.4 m)

| flat | slope | slope_inv | stairs | stairs_inv | random_rough | wave | total |
|---:|---:|---:|---:|---:|---:|---:|---:|
| 32/32 | 31/32 | 32/32 | 31/32 | 31/32 | 32/32 | 32/32 | **221/224** |

224/224 survived; `toe_up_ratio` 0.10-0.27 (preliminary foot-flat version was 0.60).
Reference: mjlab tuned model_2249 = 209/224.
