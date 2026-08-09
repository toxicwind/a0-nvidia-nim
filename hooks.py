"""NVIDIA NIM provider plugin — lifecycle hooks.

The plugin is pure configuration (conf/model_providers.yaml + one tiny
extensible-function extension for NVAPI_KEY fallback). It needs no
install-time setup. The framework will auto-discover the YAML and
the extension on next run_ui restart.
"""


async def install() -> None:
    """Plugin installation hook (no-op)."""
    return None


async def pre_update() -> None:
    """Pre-update hook (no-op)."""
    return None
