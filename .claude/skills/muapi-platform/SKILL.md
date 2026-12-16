---
name: muapi-platform
version: 0.1.0
description: Setup and utility scripts for muapi.ai — configure API keys, test connectivity, and poll for async generation results
---

## House rules for this repo (read before any MuAPI call)

- **Every generation spends the user's MuAPI credits.** Before running one,
  tell the user the model, what will be generated, how many outputs, and the
  price if the catalog lists it (`muapi-models` skill), then wait for their OK.
  Generate one test before batches.
- **Faces:** only use face swap, try-on, lipsync or "same person" prompts with
  people the user says agreed to it (their own models, team or clients).
  Never put a real public figure or any other real person into a scene they
  were not in.
- **No "spicy" / unrestricted modes or models.** Use the standard variants.
- **No watermark removal** on footage the user does not own.
- **Do not change Claude's own settings** (`~/.claude/settings.json` etc.) or
  route Claude through MuAPI.
- **Key:** the API key is injected by the session's network proxy for
  `api.muapi.ai`. Never ask the user to paste it in chat and never run
  `muapi auth configure` (it reads the clipboard). If `MUAPI_API_KEY` /
  `MUAPI_KEY` are unset, export a placeholder for the command:
  `export MUAPI_API_KEY=proxy MUAPI_KEY=proxy`.
- Save outputs under `media_outputs/` (git-ignored) or `$MUAPI_OUTPUT_DIR`.


# ⚙️ MuAPI Platform Utilities

**Setup and polling utilities for the muapi.ai platform.**

Configure your API key, verify connectivity, and poll for async generation results.

## Available Scripts

| Script | Description |
| :--- | :--- |
| `setup.sh` | Configure API key, show config, test key validity |
| `check-result.sh` | Poll for async generation results by request ID |

## Quick Start

```bash
# Save your API key
bash setup.sh --add-key "YOUR_MUAPI_KEY"

# Show current configuration
bash setup.sh --show-config

# Test API key validity
bash setup.sh --test

# Poll for a result (waits for completion)
bash check-result.sh --id "your-request-id"

# Check once without polling
bash check-result.sh --id "your-request-id" --once
```

## Requirements

- `curl`
