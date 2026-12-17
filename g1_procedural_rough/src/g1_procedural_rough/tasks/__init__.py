"""UniLab task registry entry point for the G1 procedural rough task."""

from unilab.managers import command_manager


def _patch_close_time_command_metrics() -> None:
    """Avoid UniLab 1.6.4's inference-tensor crash in ``env.close()``.

    UniLab issue #2700/#2723: deferred command reset-metric accumulators are
    first allocated inside rsl_rl's ``torch.inference_mode()`` rollout, so the
    host cannot zero them at close.  The upstream fix lands after 1.6.7; this
    task-local shim drops only the close-time metric drain, never training or
    reward computation.
    """

    original = command_manager.CommandManager.publish_pending_reset_metrics

    def _safe_publish(self):
        try:
            return original(self)
        except RuntimeError as exc:
            if "inference tensor" not in str(exc):
                raise
            self._pending_metric_dirty = False
            return {}

    command_manager.CommandManager.publish_pending_reset_metrics = _safe_publish


_patch_close_time_command_metrics()

from unilab.base import registry
from unilab.envs import ManagerBasedRlEnvCfg, make_manager_based_rl_env

from . import g1_rough

registry.register_env_config("UnitreeG1WalkProceduralRough", ManagerBasedRlEnvCfg)
registry.register_env(
    "UnitreeG1WalkProceduralRough", make_manager_based_rl_env, sim_backend="mjwarp"
)
registry.register_env(
    "UnitreeG1WalkProceduralRough", make_manager_based_rl_env, sim_backend="mujoco"
)

__all__ = ["g1_rough"]
