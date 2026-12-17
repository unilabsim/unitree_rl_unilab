"""mjlab-style velocity terrain curriculum.

Port of ``mjlab.tasks.velocity.mdp.curriculums.terrain_levels_vel``: promote an
env when it walked at least ``promotion_fraction`` of the distance its command
asked for (including the time left after an early termination), demote when it
walked less than half.  This is competency-based, unlike UniLab's stock
``terrain_levels_by_progress`` time schedule.
"""

from __future__ import annotations

import torch
from unilab.managers.manager_base import ManagerTermBase, ManagerTermBaseCfg


class TerrainLevelsVel(ManagerTermBase):
    """Distance-based terrain promotion/demotion for the G1 rough task."""

    def __init__(self, cfg: ManagerTermBaseCfg, env) -> None:
        super().__init__(env)
        self._command_name = str(cfg.params.get("command_name", "twist"))
        self._promotion_fraction = float(cfg.params.get("promotion_fraction", 0.8))
        self._min_commanded_distance = float(cfg.params.get("min_commanded_distance", 1.0))
        self._terrain = env.scene.terrain
        if self._terrain is None or not self._terrain.is_curriculum:
            raise NotImplementedError(
                "TerrainLevelsVel requires generated terrain with curriculum=True"
            )
        self._episode_start = torch.full(
            (env.num_envs, 2), float("nan"), dtype=torch.float32, device=env.device
        )
        self._commanded_distance = torch.zeros(
            env.num_envs, dtype=torch.float32, device=env.device
        )
        self._last_step = -1

    @staticmethod
    def _ids(env, env_ids) -> torch.Tensor:
        if env_ids is None:
            return torch.arange(env.num_envs, dtype=torch.int64, device=env.device)
        if isinstance(env_ids, slice):
            return torch.arange(env.num_envs, dtype=torch.int64, device=env.device)[env_ids]
        return torch.as_tensor(env_ids, dtype=torch.int64, device=env.device).reshape(-1)

    def reset(self, env_ids=None) -> None:
        ids = self._ids(self._env, env_ids)
        self._episode_start[ids] = float("nan")
        self._commanded_distance[ids] = 0.0

    def __call__(self, env, env_ids=None, **params):
        del params
        ids = self._ids(env, env_ids)
        if ids.numel() == 0:
            return {}

        try:
            root = env.scene["robot"].body_tensor_view(env.device, ["pelvis"]).pos_w[:, 0, :2]
        except ValueError:
            # A terminal env can carry a non-finite root state at the reset
            # boundary.  The validated tensor view refuses it; read the host
            # view instead and mask those rows out of this curriculum tick.
            root = torch.as_tensor(
                env.scene["robot"].data._host_root_link_pos_w[:, :2],
                dtype=torch.float32,
                device=env.device,
            )
        finite = torch.isfinite(root).all(dim=1)
        root = torch.nan_to_num(root, nan=0.0, posinf=0.0, neginf=0.0)
        # Lazily record the spawn position after reset.  The curriculum reset
        # hook clears the row; the first step after reset re-anchors it.
        nan = torch.isnan(self._episode_start[:, 0])
        if bool(nan.any()):
            self._episode_start[nan] = root[nan]

        command = env.command_manager.get_command(self._command_name)
        cmd_xy = command[:, :2]
        if self._last_step != env.common_step_counter:
            self._commanded_distance += torch.linalg.vector_norm(cmd_xy, dim=1) * env.step_dt
            self._last_step = env.common_step_counter

        time_left = (
            env.max_episode_length_s - env.episode_length_buf * env.step_dt
        ).clamp(min=0.0)
        commanded = self._commanded_distance[ids] + torch.linalg.vector_norm(
            cmd_xy[ids], dim=1
        ) * time_left[ids]
        distance = torch.linalg.vector_norm(root[ids] - self._episode_start[ids], dim=1)

        size_x = float(env.cfg.scene.terrain.generator.size[0])
        move_up = distance > torch.clamp(
            commanded * self._promotion_fraction, max=size_x / 2.0
        )
        move_up &= commanded >= self._min_commanded_distance
        move_down = (distance < commanded * 0.5) & ~move_up

        # Freeze on the initial reset, before any step has been taken.
        if env.common_step_counter == 0:
            move_up = torch.zeros_like(move_up)
            move_down = torch.zeros_like(move_down)

        done = env.reset_buf[ids].bool()
        move_up &= done
        move_down &= done
        move_up &= finite[ids]
        move_down &= finite[ids]

        levels = self._terrain.terrain_levels[ids]
        num_rows = int(self._terrain.terrain_origins.shape[0])
        next_levels = levels + move_up.to(torch.int64) - move_down.to(torch.int64)
        overflow = next_levels >= num_rows
        if bool(overflow.any()):
            resample = env.rng.integers(
                0, num_rows - 1, (int(overflow.sum()),), dtype=torch.int64
            ).to(device=ids.device)
            next_levels = torch.where(overflow, torch.zeros_like(next_levels), next_levels)
            next_levels[overflow] = resample
        next_levels = next_levels.clamp(0, num_rows - 1)
        self._terrain.select_levels(ids, next_levels)

        levels_all = self._terrain.terrain_levels.float()
        result = {"mean": levels_all.mean(), "max": levels_all.max()}
        names = list(env.cfg.scene.terrain.generator.sub_terrains.keys())
        types = self._terrain.terrain_types
        for index, name in enumerate(names):
            mask = types == index
            if bool(mask.any()):
                result[name] = levels_all[mask].mean()
        return result


__all__ = ["TerrainLevelsVel"]
