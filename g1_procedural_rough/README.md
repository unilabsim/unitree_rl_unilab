# G1 Rough Velocity — UniLab migration (trained snapshot)

Task-only G1 29-DoF procedural rough-terrain velocity task for UniLab, migrated
from mjlab's `Mjlab-Velocity-Rough-Unitree-G1` and trained to **93/96** on the
official 3-terrain evaluation protocol.

This directory is the exact package that produced the trained checkpoints
(kept standalone, no import rewiring), plus the evaluation hook and the
robustness patches that were required to survive long mjwarp runs.

## Results

Protocol: 96 rollouts (32 per terrain), fixed command +0.6 m/s, 5 s,
pass = survive AND progress >= 2.4 m along the initial heading;
slope / inverted-slope difficulty 0.30.

| Model | flat | pyramid_slope | pyramid_slope_inv | total | survived |
|---|---:|---:|---:|---:|---:|
| **A2 @31599 (30k iters)** | 31/32 | 31/32 | 31/32 | **93/96** | 96/96 |
| **B2 @34998 (30k iters)** | 31/32 | 31/32 | 30/32 | **92/96** | 96/96 |
| G @4999 (5k iters, 4096 envs) | 27/32 | 30/32 | 30/32 | **87/96** | 96/96 |
| A2 @7000 (early checkpoint) | 32/32 | 31/32 | 32/32 | **95/96** | 96/96 |

Reference (same protocol, separate mjlab reproduction): official default at
30k = 22/96; its best at 12.5k = 50/96; the fine-tuned group at 2.2k = 84/96.
Note: the reference is an mjlab run on a different sim stack; the numbers are
a protocol-level comparison, not a head-to-head on identical physics.

## Training

```bash
# A2 (main line, 2048 envs, 30k iters)
uv run g1-proc-rough train --algo ppo --task g1_walk_procedural_rough --sim mjwarp \
  algo.num_envs=2048 algo.max_iterations=30000 training.no_play=true

# G (4096 envs, mjlab's env count; faster per iteration)
uv run g1-proc-rough train --algo ppo --task g1_walk_procedural_rough --sim mjwarp \
  algo.num_envs=4096 algo.max_iterations=5000 training.no_play=true
```

Resume from a checkpoint:

```bash
uv run g1-proc-rough train --algo ppo --task g1_walk_procedural_rough --sim mjwarp \
  algo.num_envs=2048 algo.max_iterations=30000 \
  algo.load_run=<run_dir_name> training.no_play=true
```

## Evaluation

The per-terrain eval is an opt-in hook in `unilab.scripts.train_rsl_rl`
(see `patches/EVAL_METRICS_HOOK.md`). Set `G1_EVAL_METRICS=1`, pick a fixed
difficulty terrain config, and read the `[G1_EVAL]{...}` JSON line:

```bash
G1_EVAL_METRICS=1 uv run python -m unilab.scripts.train_rsl_rl \
  --config-dir src/g1_procedural_rough/conf/ppo --config-name config \
  task=g1_walk_procedural_rough/mjwarp \
  algo.load_run=<run_dir_name> algo.checkpoint=<iter> \
  training.play_only=true training.no_play=false training.play_env_num=32 \
  training.play_render_mode=record \
  env.scene.terrain.generator._target_=g1_procedural_rough.tasks.g1_rough.terrain.G1FlatEvalTerrainCfg
```

Terrain configs: `G1FlatEvalTerrainCfg`, `G1SlopeEvalTerrainCfg`,
`G1SlopeInvEvalTerrainCfg` (fixed difficulty 0.30, 32 columns).

## Robustness patches

Long mjwarp runs hit non-finite body states after blown-up contacts. The
following guards keep PPO alive (the `nan_detection` termination resets only
the offending env):

- `unilab/base/entity.py`: `_tracked_table` / `_validate_tensor_sensor` apply
  `nan_to_num` instead of raising (`patches/unilab_entity_nan_guard.patch`).
- `unilab/envs/manager_based_rl_env.py`: reward buffer `nan_to_num` guard
  (`patches/unilab_reward_nan_guard.patch`).
- `unilab/scripts/train_rsl_rl.py`: opt-in `G1_EVAL_METRICS` eval hook
  (`patches/EVAL_METRICS_HOOK.md`).
- Video recording only: `patches/PLAYBACK_PATCHES.md` (persistent scene dir +
  visual-model fallback + `cam_tracking`).

## Assets

`src/g1_procedural_rough/assets/robots/g1` is a **symlink** to
`src/unitree_rl_unilab/assets/robots/g1` to avoid duplicating the 53 MB G1
meshes. If you move this package out of the repo, replace the symlink with a
real copy of that directory.

## Weights

Checkpoints and eval artifacts are attached to the GitHub release
`g1-rough-a2-30k` on this repository:

- `model_31599.pt` (A2, 30k) · `model_34998.pt` (B2, 30k) · `model_4999.pt` (G, 5k)
- eval JSONs (`flat/slope/slope_inv`), 3-terrain comparison video, HUD eval video
