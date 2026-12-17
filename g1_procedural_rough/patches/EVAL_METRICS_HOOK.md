# Per-terrain eval metrics hook (training unaffected)

unilab/scripts/train_rsl_rl.py::play_ppo gained an opt-in hook:

    if os.environ.get("G1_EVAL_METRICS") == "1":
        _g1_eval_metrics(session, cfg); return None

It resets the play session, rolls out 5 s (250 steps at 0.02 s), tracks the
pelvis root position and reset_buf, and prints:

    [G1_EVAL]{"envs":32,"steps":250,"survived":32,"passed":31,
              "mean_progress_m":2.746,"mean_progress_passed_m":2.759}

Pass criterion (same as the official mjlab eval): survive 5 s AND progress
>= 2.4 m along the initial heading, at fixed +0.6 m/s command, terrain
difficulty 0.30 (slope/slope_inv), flat for the flat case.

Terrain cfgs: G1FlatEvalTerrainCfg / G1SlopeEvalTerrainCfg /
G1SlopeInvEvalTerrainCfg (num_rows=1, num_cols=32, fixed difficulty).
