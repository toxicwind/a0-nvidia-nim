"""NVIDIA NIM API key fallback.

If the framework's default `get_api_key("nvidia_nim")` returns empty / "None",
fall back to NVIDIA's own canonical environment variable names. This matches
NVIDIA's official documentation which calls the key `NVAPI_KEY` (and which
the `nvcr.io` and `build.nvidia.com` SDKs read by default).

Path convention: extensions/python/_functions/<module>/<qualname>/<start|end>/
    module   = `models`  (where get_api_key lives)
    qualname = `get_api_key`
    phase    = `end`     (after the original returns)

This is the same pattern used by plugins/_oauth for OAuth account dummy keys.
"""
from __future__ import annotations

import os

from helpers.extension import Extension


_NVIDIA_SERVICE = "nvidia_nim"
_NVIDIA_KEY_FALLBACKS = (
    "NVIDIA_API_KEY",     # name used in NVIDIA's own official Python example
                          # (build.nvidia.com docs) -- checked first so users
                          # following the documented example work out of the box.
    "NVAPI_KEY",          # NVIDIA's own canonical env-var name
    "NGC_API_KEY",        # NVIDIA GPU Cloud (legacy alias)
)


class NvidiaNimApiKeyFallback(Extension):
    def execute(self, data: dict | None = None, **kwargs):
        del kwargs
        if not isinstance(data, dict):
            return

        # Identify which service the caller asked about.
        args = data.get("args")
        call_kwargs = data.get("kwargs")
        service = ""
        if isinstance(args, (list, tuple)) and args:
            service = str(args[0] or "")
        elif isinstance(call_kwargs, dict):
            service = str(call_kwargs.get("service") or "")

        if service.lower() != _NVIDIA_SERVICE:
            return

        # Only override if the original returned nothing.
        result = str(data.get("result") or "").strip()
        if result and result != "None":
            return

        # os.environ covers both the process env and usr/.env (loaded by
        # helpers.dotenv.load_dotenv() at framework startup, override=True).
        for env_name in _NVIDIA_KEY_FALLBACKS:
            value = str(os.environ.get(env_name) or "").strip()
            if value and value != "None":
                data["result"] = value
                return
