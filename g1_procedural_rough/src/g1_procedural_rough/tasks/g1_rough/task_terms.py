"""Task-level terms that close the hip-support / crouch reward loophole."""

from __future__ import annotations

import numpy as np
import torch
from unilab.managers.manager_base import ManagerTermBase, ManagerTermBaseCfg
from unilab.tasks.locomotion.common.gait_terms import _FootContactTerm
from unilab.utils.math import quat_apply_inverse


class HipContactPenalty(_FootContactTerm):
    """Return one when any pelvis/hip collision geom touches the terrain."""

    def __call__(self, env, **params) -> torch.Tensor:
        del params
        return self._contact_feet(env)[:, 0].to(torch.float32)


class HipContactTermination(HipContactPenalty):
    """Terminate an env that supports itself on the pelvis or hips."""

    def __call__(self, env, **params) -> torch.Tensor:
        del params
        return self._contact_feet(env)[:, 0]


class TerrainBaseHeight(ManagerTermBase):
    """Squared error between base height above terrain and a target height."""

    def __init__(self, cfg: ManagerTermBaseCfg, env) -> None:
        super().__init__(env)
        self._target = float(cfg.params.get("target_height", 0.75))
        self._asset = env.scene["robot"]
        spawn = env._backend.get_terrain_spawn_data()
        if spawn is None or spawn.sample_height is None:
            raise NotImplementedError(
                "TerrainBaseHeight requires backend terrain spawn data with sample_height"
            )
        self._sample_height = spawn.sample_height

    def _height(self, env) -> np.ndarray:
        try:
            base = (
                env.scene["robot"]
                .body_tensor_view(env.device, ["pelvis"])
                .pos_w[:, 0, :]
                .detach()
                .cpu()
                .numpy()
            )
        except Exception:
            # Non-finite terminal state at the reset boundary: read the host
            # view instead; the curriculum/termination tick must not crash.
            try:
                base = np.asarray(
                    env.scene["robot"].data._host_root_link_pos_w, dtype=np.float64
                )[:, :3]
            except Exception:
                # The host view can also be non-finite after a blown-up
                # contact. Fall back to the target height so this env is
                # neither terminated nor rewarded until nan resets it.
                return np.full((int(env.num_envs),), self._target, dtype=np.float64)
        base = np.nan_to_num(base, nan=0.0, posinf=0.0, neginf=0.0)
        terrain_z = np.asarray(self._sample_height(base[:, :2]), dtype=np.float64)
        height = base[:, 2] - terrain_z
        return np.nan_to_num(height, nan=self._target, posinf=self._target, neginf=self._target)

    def __call__(self, env, **params) -> torch.Tensor:
        del params
        height = self._height(env)
        value = np.square(height - self._target)
        value = np.clip(value, 0.0, 10.0)
        return torch.as_tensor(value, dtype=torch.float32, device=env.device)


class TerrainBaseHeightBelowMinimum(TerrainBaseHeight):
    """Terminate when the base sinks below a minimum height above terrain."""

    def __init__(self, cfg: ManagerTermBaseCfg, env) -> None:
        super().__init__(cfg, env)
        self._minimum = float(cfg.params.get("minimum_height", 0.45))

    def __call__(self, env, **params) -> torch.Tensor:
        del params
        return torch.as_tensor(
            self._height(env) < self._minimum, dtype=torch.bool, device=env.device
        )


class FootFlatStancePenalty(_FootContactTerm):
    """Penalize non-flat sole orientation while a foot is in stance.

    Returns the sum over feet of ``||projected_gravity_xy||^2`` expressed in
    the foot frame, gated by the foot contact sensors (stance phase only).
    Use a negative weight. Targets toe-tipping / heel-first contacts.
    """

    _allowed_params = _FootContactTerm._allowed_params | {"body_names", "std"}

    def __init__(self, cfg: ManagerTermBaseCfg, env) -> None:
        super().__init__(cfg, env)
        names = cfg.params.get(
            "body_names", ("left_ankle_roll_link", "right_ankle_roll_link")
        )
        self._body_names = tuple(names)
        self._std = float(cfg.params.get("std", 0.05))

    def __call__(self, env, **params) -> torch.Tensor:
        del params
        contact = self._contact_feet(env).to(torch.float32)
        robot = env.scene[self.entity_name]
        view = robot.body_tensor_view(env.device, list(self._body_names))
        quat = view.quat_w
        n, f = quat.shape[0], quat.shape[1]
        gravity_w = robot.data.gravity_vec_w(env.device)[0]
        pg = quat_apply_inverse(
            quat.reshape(-1, 4), gravity_w.expand(n * f, 3)
        ).reshape(n, f, 3)
        nonflat = torch.sum(torch.square(pg[:, :, :2]), dim=2)
        return torch.sum(nonflat * contact, dim=1)


class FootFullContactReward(_FootContactTerm):
    """Reward full sole contact (all heel+toe sensors) during stance.

    Each foot exposes four sole sensors (heel-left/right, toe-left/right).
    A toe-up or heel-first stance keeps only two of them active; this term
    rewards all four being active while the foot is in stance.
    """

    def __call__(self, env, **params) -> torch.Tensor:
        del params
        values = self._contact_values(env)
        full = []
        for columns in self._columns:
            c = values[:, columns.to(values.device)]
            active = c.sum(dim=1)
            full.append((active == c.shape[1]) & c.any(dim=1))
        return torch.stack(full, dim=1).to(torch.float32).mean(dim=1)


class ToeUpStancePenalty(_FootContactTerm):
    """Penalize heel-only contact (toe lifted) during stance.

    Sole sensors 0/1 sit at the heel (x=-0.05) and 2/3 at the toe (x=+0.12).
    A toe-up stance keeps only the heel sensors active; this term penalizes
    that pattern directly, complementing the full-contact reward.
    """

    def __call__(self, env, **params) -> torch.Tensor:
        del params
        values = self._contact_values(env)
        pen = []
        for columns in self._columns:
            c = values[:, columns.to(values.device)]
            heel = c[:, :2].any(dim=1)
            toe = c[:, 2:].any(dim=1)
            pen.append(heel & ~toe)
        return torch.stack(pen, dim=1).to(torch.float32).mean(dim=1)


class StandStillPenalty(ManagerTermBase):
    """Penalize a moving command that produces almost no planar motion."""

    def __init__(self, cfg: ManagerTermBaseCfg, env) -> None:
        super().__init__(env)
        self._command_name = str(cfg.params.get("command_name", "twist"))
        self._min_command = float(cfg.params.get("min_command", 0.3))
        self._min_speed = float(cfg.params.get("min_speed", 0.2))

    def __call__(self, env, **params) -> torch.Tensor:
        del params
        command = env.command_manager.get_command(self._command_name)
        command_speed = torch.linalg.vector_norm(command[:, :2], dim=1)
        velocity = np.asarray(
            env.scene["robot"].data._host_root_link_lin_vel_w, dtype=np.float32
        )[:, :2]
        speed = torch.as_tensor(
            np.linalg.norm(velocity, axis=1), dtype=torch.float32, device=env.device
        )
        return ((command_speed > self._min_command) & (speed < self._min_speed)).to(
            torch.float32
        )


class TerrainFootClearance(_FootContactTerm):
    """Penalize swing-foot height deviation from a terrain-relative target.

    mjlab's ``feet_clearance`` uses a terrain height sensor; UniLab's built-in
    term assumes flat world-frame z.  This port samples the generated hfield
    under each foot and only charges the swing foot (contact flag false).
    """

    _allowed_params = _FootContactTerm._allowed_params | {"target_height"}

    def __init__(self, cfg: ManagerTermBaseCfg, env) -> None:
        super().__init__(cfg, env)
        self._target = float(cfg.params.get("target_height", 0.1))
        spawn = env._backend.get_terrain_spawn_data()
        if spawn is None or spawn.sample_height is None:
            raise NotImplementedError(
                "TerrainFootClearance requires backend terrain spawn data with sample_height"
            )
        self._sample_height = spawn.sample_height
        self._body_names = ("left_ankle_roll_link", "right_ankle_roll_link")

    def __call__(self, env, **params) -> torch.Tensor:
        del params
        contact = self._contact_feet(env)  # (N, 2) bool
        try:
            view = env.scene["robot"].body_tensor_view(env.device, list(self._body_names))
            pos = view.pos_w.detach().cpu().numpy()
        except ValueError:
            return torch.zeros(env.num_envs, dtype=torch.float32, device=env.device)
        pos = np.nan_to_num(pos, nan=0.0, posinf=0.0, neginf=0.0)
        terrain_z = np.asarray(
            self._sample_height(pos[:, :, :2].reshape(-1, 2)), dtype=np.float64
        ).reshape(pos.shape[0], 2)
        height = pos[:, :, 2] - terrain_z
        swing = (~contact).cpu().numpy()
        cost = np.square(height - self._target) * swing
        cost = np.clip(cost, 0.0, 10.0)
        return torch.as_tensor(cost.sum(axis=1), dtype=torch.float32, device=env.device)


__all__ = [
    "HipContactPenalty",
    "HipContactTermination",
    "StandStillPenalty",
    "TerrainBaseHeight",
    "TerrainBaseHeightBelowMinimum",
    "TerrainFootClearance",
]
