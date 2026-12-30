"""NiceGUI entry point and lifecycle management for M.E.S.H. Core."""

from __future__ import annotations

import argparse
from dataclasses import replace

from nicegui import app, ui

from mesh.config import AppConfig, load_config
from mesh.logging_setup import configure_logging, install_error_handlers
from mesh.model_assets import MODEL_DIR, MODEL_ROUTE, mount_vehicle_variants
from mesh.physical_camera import get_physical_camera_manager, mount_physical_camera_routes
from mesh.registry import ModuleRegistry, register_default_modules


def create_app(config: AppConfig | None = None) -> tuple[AppConfig, ModuleRegistry]:
    """Initialize configuration, logging, error handling, lifecycle hooks, and routes."""
    cfg = config or load_config()
    logger = configure_logging(cfg.log_level)
    install_error_handlers(app, logger)

    if MODEL_DIR.is_dir():
        app.add_static_files(MODEL_ROUTE, MODEL_DIR)

    mount_vehicle_variants(app)
    mount_physical_camera_routes(app)
    registry = ModuleRegistry()
    register_default_modules(registry)
    registry.mount_pages()

    def _on_startup() -> None:
        from mesh.settings_service import get_settings_service
        from mesh.sim_backend import get_simulation_services

        settings = get_settings_service()
        settings.load_persisted()
        settings.bind_timing_persistence()
        services = get_simulation_services()
        for svc in services.values():
            svc.start()
        logger.info(
            "M.E.S.H. Core starting on http://%s:%s (%d modules registered; %d headless simulations running)",
            cfg.host,
            cfg.port,
            len(registry.list_modules()),
            len(services),
        )

    def _on_shutdown() -> None:
        from mesh.controller import get_controller_service
        from mesh.sim_backend import get_simulation_services

        get_physical_camera_manager().stop_all()
        get_controller_service().stop()
        for svc in get_simulation_services().values():
            svc.stop()
        logger.info("M.E.S.H. Core shutting down")

    app.on_startup(_on_startup)
    app.on_shutdown(_on_shutdown)
    return cfg, registry


def _parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Launch M.E.S.H. Core NiceGUI app.")
    parser.add_argument("--config", type=str, default=None, help="Optional JSON config path.")
    parser.add_argument("--host", type=str, default=None, help="Bind host (default: 127.0.0.1).")
    parser.add_argument("--port", type=int, default=None, help="Bind port (default: 8080).")
    parser.add_argument("--no-show", action="store_true", help="Do not auto-open browser.")
    return parser.parse_args()


def main() -> None:
    """CLI entry point for M.E.S.H. Core."""
    args = _parse_args()
    cfg = load_config(args.config)
    if args.host is not None:
        cfg = replace(cfg, host=args.host)
    if args.port is not None:
        cfg = replace(cfg, port=args.port)
    if args.no_show:
        cfg = replace(cfg, show=False)

    cfg, _ = create_app(cfg)
    ui.run(
        host=cfg.host,
        port=cfg.port,
        title=cfg.title,
        reload=cfg.reload,
        show=cfg.show,
    )


if __name__ == "__main__":
    main()
