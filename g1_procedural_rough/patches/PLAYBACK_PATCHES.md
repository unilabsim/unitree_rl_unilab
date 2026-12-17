# Video playback patches (recording only; training unaffected)

1. unisim/backend/mjwarp/materialization.py
   - Replaced TemporaryDirectory with a persistent dir
     (/tmp/unilab_mjwarp_scene_persist_<pid>) so the materialized scene.xml
     survives until offline playback. Without this, playback raised
     "offline playback visual model does not exist".

2. unisim/backend/mjwarp/backend.py::get_playback_model
   - If scene_visual_model_file is missing, fall back to scene_model_file
     before validation (keeps recording alive on scene cleanup).

3. Runtime flag (no code change)
   - training.cam_tracking=true training.cam_tracking_env_idx=0
     makes the offline renderer track env 0 (+2 neighbours) instead of a
     static terrain view.

Applied commit: e5df58a (tag playback-video-20261216).
Video: logs/rsl_rl_ppo/UnitreeG1WalkProceduralRough/2026-12-16_09-56-08_mjwarp/play_video.mp4
