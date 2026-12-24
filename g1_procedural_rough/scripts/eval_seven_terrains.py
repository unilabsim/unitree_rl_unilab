#!/usr/bin/env python3
"""Run the fixed seven-terrain G1 evaluation and optionally compose a grid video."""

from __future__ import annotations

import argparse
import os
import shutil
import subprocess
import sys
from pathlib import Path

from g1_procedural_rough.tasks.g1_rough import EVAL_TERRAIN_CONFIGS

TASK = "g1_walk_procedural_rough"
TASK_NAME = "UnitreeG1WalkProceduralRough"
_VIDEO_LABELS = (
    "Flat",
    "Pyramid slope",
    "Inverted pyramid slope",
    "Pyramid stairs",
    "Inverted pyramid stairs",
    "Random rough",
    "Wave terrain",
)


def _parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--load-run", default="H6_5k_local")
    parser.add_argument("--checkpoint", default="4999")
    parser.add_argument("--sim", choices=("mjwarp", "mujoco"), default="mjwarp")
    parser.add_argument("--steps", type=int, default=500)
    parser.add_argument("--play-envs", type=int, default=4)
    parser.add_argument(
        "--output-dir",
        type=Path,
        default=Path("eval_outputs") / "seven_terrains",
    )
    parser.add_argument(
        "--compose-grid",
        action="store_true",
        help="Use ffmpeg to compose the seven clips into one 4x2 MP4.",
    )
    return parser.parse_args()


def _target_path(config_class: type[object]) -> str:
    return f"{config_class.__module__}.{config_class.__qualname__}"


def _run_one(
    *,
    root: Path,
    run_dir: Path,
    output_dir: Path,
    label: str,
    config_class: type[object],
    args: argparse.Namespace,
) -> Path:
    playback_path = run_dir / "play_video.mp4"
    if playback_path.exists():
        playback_path.unlink()

    command = [
        sys.executable,
        "-m",
        "g1_procedural_rough.cli",
        "eval",
        "--algo",
        "ppo",
        "--task",
        TASK,
        "--sim",
        args.sim,
        f"algo.load_run={args.load_run}",
        f"algo.checkpoint={args.checkpoint}",
        "training.no_play=false",
        f"training.play_steps={args.steps}",
        f"training.play_env_num={args.play_envs}",
        "training.play_render_mode=record",
        "training.cam_tracking=true",
        "training.cam_tracking_env_idx=0",
        "training.cam_distance=3.2",
        "training.cam_elevation=-8",
        "training.cam_azimuth=90",
        f"env.scene.terrain.generator._target_={_target_path(config_class)}",
    ]
    environment = os.environ.copy()
    environment.setdefault("MUJOCO_GL", "egl")
    environment.setdefault("HF_HUB_OFFLINE", "1")
    environment.setdefault("TRANSFORMERS_OFFLINE", "1")
    environment.setdefault("WANDB_MODE", "disabled")
    source_path = str(root / "src")
    environment["PYTHONPATH"] = (
        f"{source_path}{os.pathsep}{environment['PYTHONPATH']}"
        if environment.get("PYTHONPATH")
        else source_path
    )
    subprocess.run(command, cwd=root, env=environment, check=True)

    if not playback_path.is_file() or playback_path.stat().st_size == 0:
        raise RuntimeError(f"Playback did not produce a video for {label}: {playback_path}")
    destination = output_dir / f"{label}.mp4"
    shutil.copy2(playback_path, destination)
    return destination


def _compose_grid(clips: list[Path], destination: Path, duration_s: float) -> None:
    if shutil.which("ffmpeg") is None:
        raise RuntimeError("--compose-grid requires ffmpeg on PATH")
    inputs = [item for clip in clips for item in ("-i", str(clip))]
    labels = [
        "Flat",
        "Pyramid slope",
        "Inverted pyramid slope",
        "Pyramid stairs",
        "Inverted pyramid stairs",
        "Random rough",
        "Wave terrain",
    ]
    filters = []
    for index, label in enumerate(labels):
        filters.append(
            f"[{index}:v]scale=640:360,"
            "drawtext=fontfile=/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf:"
            f"text='{label}':x=18:y=18:fontsize=24:fontcolor=white:"
            f"box=1:boxcolor=black@0.6:boxborderw=8[v{index}]"
        )
    filters.append(
        "[7:v]scale=640:360,"
        "drawtext=fontfile=/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf:"
        "text='H6 model 4999 | 7 fixed terrains':x=(w-text_w)/2:y=(h-text_h)/2:"
        "fontsize=24:fontcolor=white[v7]"
    )
    filters.extend(
        (
            "[v0][v1][v2][v3]xstack=inputs=4:layout=0_0|640_0|1280_0|1920_0[top]",
            "[v4][v5][v6][v7]xstack=inputs=4:layout=0_0|640_0|1280_0|1920_0[bottom]",
            "[top][bottom]vstack=inputs=2[outv]",
        )
    )
    command = [
        "ffmpeg",
        "-y",
        *inputs,
        "-f",
        "lavfi",
        "-i",
        f"color=c=black:s=1280x720:r=50:d={duration_s}",
        "-filter_complex",
        ";".join(filters),
        "-map",
        "[outv]",
        "-an",
        "-c:v",
        "libx264",
        "-preset",
        "medium",
        "-crf",
        "20",
        "-pix_fmt",
        "yuv420p",
        "-movflags",
        "+faststart",
        str(destination),
    ]
    subprocess.run(command, cwd=destination.parent, check=True)


def main() -> int:
    args = _parse_args()
    root = Path(__file__).resolve().parents[1]
    output_dir = (root / args.output_dir).resolve()
    output_dir.mkdir(parents=True, exist_ok=True)
    run_dir = root / "logs" / "rsl_rl_ppo" / TASK_NAME / args.load_run
    clips = [
        _run_one(
            root=root,
            run_dir=run_dir,
            output_dir=output_dir,
            label=label,
            config_class=config_class,
            args=args,
        )
        for label, config_class in EVAL_TERRAIN_CONFIGS
    ]
    print(f"Wrote {len(clips)} terrain clips to {output_dir}")
    if args.compose_grid:
        grid_path = output_dir / "seven_terrains_grid.mp4"
        _compose_grid(clips, grid_path, args.steps * 0.02)
        print(f"Wrote grid video to {grid_path}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
