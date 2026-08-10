# NVIDIA NIM Provider Plugin

Drop-in model provider plugin that registers **NVIDIA NIM** (`https://integrate.api.nvidia.com/v1`) as an OpenAI-compatible chat, utility, and embedding model provider in Agent Zero.

Survives `git pull` and framework updates — no core code is touched.

## Why a plugin and not a hand edit

Before this plugin, the only way to add NVIDIA NIM was to hand-edit `conf/model_providers.yaml` and `models.py`. The moment Agent Zero was updated, the changes disappeared. Plugins are tracked as runtime data, so they persist.

## Quick start (3 steps)

### 1. Add your NVIDIA NIM API key

Get a key at <https://build.nvidia.com/> → **Get API Key** (the long `nvapi-...` string).

Open `usr/secrets.env` (this file is gitignored, safe for secrets) and add **one** of:

```bash
# Preferred (framework-idiomatic)
API_KEY_NVIDIA_NIM=nvapi-xxxxxxxxxxxxxxxxxxxxxxxx

# Aliases also recognised:
# NVIDIA_NIM_API_KEY=nvapi-...
# NVIDIA_NIM_API_TOKEN=nvapi-...
# NVAPI_KEY=nvapi-...           # NVIDIA's own env-var name
```

You can stack multiple keys with a comma for round-robin load distribution:

```bash
API_KEY_NVIDIA_NIM=nvapi-key1...,nvapi-key2...
```

Save the file, then bounce the framework so the new env var is loaded:

```bash
docker exec agent-zero-main supervisorctl restart run_ui
```

### 2. Enable the plugin

In the WebUI → **Settings → External** → **NVIDIA NIM**, flip the toggle ON. The plugin ships with `always_enabled: true`, so it should already be active — this step is only a safety check.

### 3. Pick a model

In **Settings → Models** → Chat or Utility:

1. Set the **Provider** dropdown to `NVIDIA NIM`.
2. The model list is auto-discovered from `https://integrate.api.nvidia.com/v1/models` using your `Authorization: Bearer <key>` header. Pick any model — popular picks:
   - `meta/llama-3.1-70b-instruct`
   - `meta/llama-3.1-405b-instruct`
   - `mistralai/mistral-large-2-instruct`
   - `google/gemma-3-27b-it`
   - `nvidia/llama-3.1-nemotron-70b-instruct`
   - `openai/gpt-oss-120b` (the OpenAI gpt-oss models hosted by NIM)

The exact model slug must match the entry returned by `GET /v1/models` (case-sensitive). The dropdown enforces this.

## How it works

| Concern | Where it lives |
|---|---|
| Provider registration | `conf/model_providers.yaml` — merged by `helpers/providers.py::ProviderManager` at startup |
| Model discovery | `plugins/_model_config/api/model_search.py::_fetch_models` — auto-calls `GET {api_base}/models` with `Authorization: Bearer <key>` |
| API key lookup | `models.py::get_api_key("nvidia_nim")` — checks `API_KEY_NVIDIA_NIM` / `NVIDIA_NIM_API_KEY` / `NVIDIA_NIM_API_TOKEN` / `NVAPI_KEY` |
| LiteLLM transport | `litellm_provider: openai` — LiteLLM speaks OpenAI-protocol to `api_base` with `api_key` |
| Chat call | `models.py::unified_call` → `litellm.acompletion(model="nvidia_nim/<name>", api_base=..., api_key=...)` |

## Adding NVIDIA NIM models to your fallback list

In the **WebUI → Settings → Models → Edit Preset → Additional parameters** box, you can add entries like:

```yaml
fallbacks=[{"model":"nvidia_nim/meta/llama-3.1-70b-instruct"}]
```

Or in `presets.yaml` (the preset file format) under `chat.kwargs.fallbacks`:

```yaml
- model: nvidia_nim/meta/llama-3.1-70b-instruct
- model: nvidia_nim/google/gemma-3-27b-it
- model: nvidia_nim/openai/gpt-oss-120b
```

Note the model names must match exactly what `GET /v1/models` returns — the provider prefix is **already** `nvidia_nim/`, so do not double-prefix.

## Troubleshooting

### "Provider not found" or empty model dropdown
- Confirm `conf/model_providers.yaml` is in the right path: `usr/plugins/nvidia_nim/conf/model_providers.yaml` (NOT inside `usr/secrets.env`).
- Bounce `run_ui` after any plugin file change.
- Check `supervisorctl tail run_ui` for YAML parse errors.

### "401 Unauthorized" on model list fetch
- Your `API_KEY_NVIDIA_NIM` is missing or wrong. The same key must be valid at <https://build.nvidia.com/>. Test in CLI:
  ```bash
  curl -H "Authorization: Bearer $API_KEY_NVIDIA_NIM" https://integrate.api.nvidia.com/v1/models
  ```

### "404 Not Found" on chat call
- The model slug doesn't exist on NVIDIA NIM. Open the WebUI model dropdown again and pick from the auto-discovered list, or hit `GET /v1/models` directly with your key to see what's available.

### Plugin not active
- Check `usr/plugins/nvidia_nim/.toggle-1` exists. If it's missing, the WebUI toggle is OFF — flip it ON, then bounce `run_ui`.

## Files

```
usr/plugins/nvidia_nim/
├── plugin.yaml                       # Plugin manifest
├── conf/
│   └── model_providers.yaml          # Registers nvidia_nim for chat/utility/embedding
├── default_config.yaml               # Settings defaults
└── README.md                         # This file
```

## Uninstalling

```bash
rm -rf usr/plugins/nvidia_nim
docker exec agent-zero-main supervisorctl restart run_ui
```

The plugin is self-contained — no symlinks, no managed services, no files outside its own folder.
