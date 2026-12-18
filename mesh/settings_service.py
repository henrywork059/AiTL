"""Service, connection, configuration, and health monitoring for M.E.S.H. Core."""

from __future__ import annotations

from mesh.contracts import EndpointConfig, ModuleStatus
from mesh.controller import get_controller_service
from mesh.obs_provider import ProviderMode, get_observation_provider
from mesh.sim_backend import fetch_simulator_snapshot, get_simulation_service


class SettingsService:
    """Manages local endpoint configuration, health checks, and recovery actions."""

    def get_endpoint(self) -> EndpointConfig:
        return get_observation_provider().endpoint

    def get_provider_mode(self) -> ProviderMode:
        return get_observation_provider().mode

    def update_connection(
        self,
        *,
        host: str,
        port: int,
        timeout_s: float,
        mode: ProviderMode,
    ) -> EndpointConfig:
        endpoint = EndpointConfig(
            host=host.strip() or "127.0.0.1",
            port=max(1, min(65535, int(port))),
            timeout_s=max(0.2, float(timeout_s)),
        )
        provider = get_observation_provider()
        provider.endpoint = endpoint
        provider.mode = mode
        return endpoint

    def test_http_connection(self) -> tuple[bool, str]:
        endpoint = self.get_endpoint()
        snap = fetch_simulator_snapshot(endpoint)
        if snap is None:
            return False, f"Unreachable: http://{endpoint.host}:{endpoint.port}/observations"
        return True, f"Connected (tick={snap.tick}, phase={snap.phase})"

    def collect_health(self) -> tuple[ModuleStatus, ...]:
        sim = get_simulation_service()
        obs = get_observation_provider()
        ctrl = get_controller_service()

        sim_status = ModuleStatus(
            module="simulation",
            state="running" if sim.is_running else "ready",
            message="In-process world active" if sim.is_running else "In-process world paused",
        )
        obs_status = ModuleStatus(
            module="observation",
            state="running",
            message=f"Mode: {obs.mode} ({obs.endpoint.host}:{obs.endpoint.port})",
        )
        ctrl_status = ModuleStatus(
            module="controller",
            state="running" if ctrl.is_running else "ready",
            message=f"Last cmd: {ctrl.last_command_status}",
        )
        return (sim_status, obs_status, ctrl_status)

    def recover_safe_state(self) -> None:
        """Stop controller, release lease, and pause simulation."""
        ctrl = get_controller_service()
        ctrl.stop()
        ctrl.release_lease()
        get_simulation_service().stop()


_DEFAULT_SETTINGS_SERVICE = SettingsService()


def get_settings_service() -> SettingsService:
    """Return the shared SettingsService instance."""
    return _DEFAULT_SETTINGS_SERVICE
