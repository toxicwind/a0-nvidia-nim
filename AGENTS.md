# nvidia_nim

> Adds NVIDIA NIM (integrate.api.nvidia.com) as an OpenAI-compatible chat-model provider. Registers the provider in the global provider list so it shows up in the chat-model selector.

**Version:** 1.0.0 · **Plugin ID:** `nvidia_nim`

## Purpose

Adds NVIDIA NIM (integrate.api.nvidia.com) as an OpenAI-compatible chat-model provider. Registers the provider in the global provider list so it shows up in the chat-model selector.

## Ownership / Layout

- `conf/model_providers.yaml` — the NIM provider entry, merged into the global provider list at boot
- `extensions/` — WebUI bits (optional — provider list update notification)

## Local Contracts

- Provider's `api_base` is baked into `conf/model_providers.yaml` (no `{config.*}` interpolation). Users who need a custom endpoint must edit the YAML directly. The user has been instructed to set per-model `api_base` in the chat-model config if a custom endpoint is needed.
- The provider requires an `NVIDIA_API_KEY` env var. The plugin does NOT store the key — read it from env at request time.

## v2.5 Status

- Provider registration uses the v2.5 `conf/model_providers.yaml` merge path.

## Verification

After install, the WebUI chat-model selector should show 'NVIDIA NIM' as a provider option. Selecting it and sending a chat must work end-to-end.

## See also

- `plugin.yaml` — manifest (name, version, settings_sections, per_project_config, per_agent_config)
- `default_config.yaml` — defaults (referenced by `install()` and the WebUI settings UI)
- `README.md` — user-facing docs (what the plugin does from a user's perspective)
- Framework references: `helpers/plugins.py` (lifecycle), `helpers/api.py` (API dispatch), `helpers/ui_server.py` (asset serving)
