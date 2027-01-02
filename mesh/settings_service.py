"""Service, persistent configuration, connection, and health monitoring for M.E.S.H. Core."""

from __future__ import annotations

import json
import logging
from pathlib import Path
from typing import Any

from mesh.contracts import EndpointConfig, ModuleStatus
from mesh.controller import get_controller_service
from mesh.obs_provider import ProviderMode, get_observation_provider
from mesh.physical_camera import PhysicalCameraConfig, get_physical_camera_manager
from mesh.sim_backend import fetch_simulator_snapshot, get_simulation_service

LOGGER = logging.getLogger(__name__)
DEFAULT_SETTINGS_PATH = Path("config/mesh_settings.json")


class SettingsService:
    """Authoritative runtime configuration, JSON persistence, health checks, and recovery."""

    def __init__(self, path: Path = DEFAULT_SETTINGS_PATH) -> None:
        self._path = path
        self.display_settings: dict[str, bool] = {
            "show_overview_cards": True,
            "show_camera_card": True,
        }
        self.j01_sim_mode: str = "standard"  # "standard" | "algorithm_testing"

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
        persist: bool = True,
    ) -> EndpointConfig:
        endpoint = EndpointConfig(
            host=host.strip() or "127.0.0.1",
            port=max(1, min(65535, int(port))),
            timeout_s=max(0.2, float(timeout_s)),
        )
        provider = get_observation_provider()
        provider.endpoint = endpoint
        provider.mode = mode
        if persist:
            self.save_persisted()
        return endpoint

    def update_display(self, key: str, value: bool) -> None:
        if key in self.display_settings:
            self.display_settings[key] = bool(value)
            self.save_persisted()

    def update_j01_sim_mode(self, mode: str, *, persist: bool = True) -> str:
        clean = mode if mode in ("standard", "algorithm_testing") else "standard"
        self.j01_sim_mode = clean
        if persist:
            self.save_persisted()
        return clean

    def load_persisted(self) -> bool:
        """Restore validated settings from JSON; ignore missing or invalid data safely."""
        if not self._path.is_file():
            return False
        try:
            raw = json.loads(self._path.read_text(encoding="utf-8"))
        except (OSError, ValueError) as exc:
            LOGGER.warning("Ignoring invalid settings file %s: %s", self._path, exc)
            return False
        if not isinstance(raw, dict):
            return False

        conn = raw.get("j01_source")
        if isinstance(conn, dict):
            mode = conn.get("mode")
            if mode in ("in_process", "http"):
                try:
                    self.update_connection(
                        host=str(conn.get("host", "127.0.0.1")),
                        port=int(conn.get("port", 8765)),
                        timeout_s=float(conn.get("timeout_s", 1.0)),
                        mode=mode,
                        persist=False,
                    )
                except (TypeError, ValueError):
                    LOGGER.warning("Ignoring invalid j01_source section in %s", self._path)

        disp = raw.get("display")
        if isinstance(disp, dict):
            for key in tuple(self.display_settings.keys()):
                if isinstance(disp.get(key), bool):
                    self.display_settings[key] = disp[key]

        j01_mode = raw.get("j01_sim_mode")
        if j01_mode in ("standard", "algorithm_testing"):
            self.j01_sim_mode = j01_mode

        cams = raw.get("cameras")
        if isinstance(cams, list):
            from mesh.camera_intelligence import CameraZone

            mgr = get_physical_camera_manager()
            for item in cams:
                if not isinstance(item, dict):
                    continue
                try:
                    pos = item.get("position", "MD-01 A")
                    if pos not in ("MD-01 A", "MD-01 B"):
                        continue
                    profile = str(item.get("model_profile", "M02"))
                    if profile not in ("M01", "M02"):
                        profile = "M02"
                    parsed_zones = []
                    raw_zones = item.get("zones")
                    if isinstance(raw_zones, list):
                        for zraw in raw_zones:
                            if isinstance(zraw, dict):
                                zobj = CameraZone.from_dict(zraw)
                                if zobj is not None:
                                    parsed_zones.append(zobj)
                    mgr.configure(
                        PhysicalCameraConfig(
                            camera_id=str(item["camera_id"]),
                            junction_id=str(item["junction_id"]),
                            position=pos,
                            stream_url=str(item["stream_url"]),
                            enabled=bool(item.get("enabled", True)),
                            model_profile=profile,
                            model_weights_path=str(item.get("model_weights_path", "")),
                            model_is_temporary=bool(item.get("model_is_temporary", False)),
                            zones=tuple(parsed_zones),
                        )
                    )
                except (KeyError, TypeError, ValueError) as exc:
                    LOGGER.warning("Skipping invalid camera entry in %s: %s", self._path, exc)

        timings = raw.get("signal_timings")
        if isinstance(timings, dict):
            from core.signals import SignalTimingConfig
            from mesh.sim_backend import get_simulation_services

            services = get_simulation_services()
            for jid, data in timings.items():
                svc = services.get(str(jid))
                if svc is None or not isinstance(data, dict):
                    continue
                try:
                    cfg = SignalTimingConfig.from_dict(data)
                    ok, errs = svc.apply_restored_timing(cfg)
                    if not ok:
                        LOGGER.warning("Ignoring invalid persisted timing for %s: %s", jid, "; ".join(errs))
                except (TypeError, ValueError) as exc:
                    LOGGER.warning("Ignoring malformed persisted timing for %s: %s", jid, exc)
        self.bind_timing_persistence()
        return True

    def bind_timing_persistence(self) -> None:
        """Persist activated timing changes whenever any world crosses a cycle boundary."""
        from mesh.sim_backend import get_simulation_services

        for svc in get_simulation_services().values():
            svc.set_timing_activated_callback(self.save_persisted)

    def save_persisted(self) -> bool:
        """Persist current validated configuration locally (UI-D04, UI-D05, NT-I05.14, CH01, TM01-R1)."""
        from mesh.sim_backend import get_simulation_services

        obs = get_observation_provider()
        mgr = get_physical_camera_manager()
        timings = {
            jid: svc.signal_state().get("active_timing")
            for jid, svc in get_simulation_services().items()
        }
        payload: dict[str, Any] = {
            "j01_source": {
                "mode": obs.mode,
                "host": obs.endpoint.host,
                "port": obs.endpoint.port,
                "timeout_s": obs.endpoint.timeout_s,
            },
            "display": dict(self.display_settings),
            "j01_sim_mode": self.j01_sim_mode,
            "signal_timings": timings,
            "cameras": [
                {
                    "camera_id": w.config.camera_id,
                    "junction_id": w.config.junction_id,
                    "position": w.config.position,
                    "stream_url": w.config.stream_url,
                    "enabled": w.config.enabled,
                    "model_profile": w.config.model_profile,
                    "model_weights_path": w.config.model_weights_path,
                    "model_is_temporary": w.config.model_is_temporary,
                    "zones": [z.to_dict() for z in w.config.zones],
                }
                for w in mgr.list_cameras()
            ],
        }
        try:
            self._path.parent.mkdir(parents=True, exist_ok=True)
            self._path.write_text(json.dumps(payload, indent=2), encoding="utf-8")
            return True
        except OSError as exc:
            LOGGER.warning("Failed to save settings to %s: %s", self._path, exc)
            return False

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
        cam_mgr = get_physical_camera_manager()
        cams = cam_mgr.list_cameras()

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
        cam_status = ModuleStatus(
            module="cameras",
            state="running" if any(w.is_running for w in cams) else "ready",
            message=f"{len(cams)} configured · {cam_mgr.detector.status_reason}",
        )
        return (sim_status, obs_status, ctrl_status, cam_status)

    def recover_safe_state(self) -> None:
        """Stop controller, release lease, and pause local J01 simulation."""
        ctrl = get_controller_service()
        ctrl.stop()
        ctrl.release_lease()
        get_simulation_service().stop()


_DEFAULT_SETTINGS_SERVICE = SettingsService()


def get_settings_service() -> SettingsService:
    """Return the shared SettingsService instance."""
    return _DEFAULT_SETTINGS_SERVICE
