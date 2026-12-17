# Non-fatal finite validation (training-side patches)

Long mjwarp runs hit non-finite body/obs/reward states after blown-up contacts.
UniLab's default fail-closed validation aborts the whole PPO run. The following
patches make the validation non-fatal: log + sanitize, and let the
`nan_detection` termination reset only the offending env.

Applied in the venv (not in this package):

1. `unilab/base/entity.py`
   - `_validate_tensor_sensor` and `_tracked_table`: `nan_to_num` instead of raise.
   - `patches/unilab_entity_nan_guard.patch` (entity `_tracked_table` diff).

2. `unilab/envs/manager_based_rl_env.py`
   - `_compute_rewards`: reward buffer `nan_to_num` guard
     (`patches/unilab_reward_nan_guard.patch`).
   - `poll_finite_validation`: packed-reset verdict raise -> warning.

3. `unilab/base/torch_env.py`
   - `poll_finite_validation`: `named.flush()` raise, NanGuard raise, and the
     final deferred raise -> warnings + `return True`.

4. `unilab/managers/{action,command,metrics,reward}_manager.py`
   - `poll_finite_validation`: raises -> warnings + sanitize (`reward_manager`
     also sanitizes `_step_reward` and `_reward_buf`).

5. Observation groups: set `nan_policy=sanitize` (default is `error`):
   ```
   ++env.observations.policy.nan_policy=sanitize
   ++env.observations.critic.nan_policy=sanitize
   ```
   (`++` is required because the key is not present in the YAML.)

6. Video recording only: `patches/PLAYBACK_PATCHES.md`.

Rationale: the fail-closed checks are useful for debugging but abort 30k-iteration
runs on a single bad env. With these patches the bad env is reset by the
`nan_detection` termination and training continues.
