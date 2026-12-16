---
name: muapi-media-editing
version: 0.1.0
description: Edit and enhance images and videos with AI via muapi.ai — prompt-based editing, upscaling, background removal, face swap, lipsync, video effects, and more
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


# ✏️ MuAPI Media Editing & Enhancement

**Advanced editing and enhancement operations for images and videos.**

Apply AI-powered edits, enhancements, and effects to existing media. Supports prompt-based editing with Flux Kontext, GPT-4o, and Midjourney, plus one-click operations like upscaling and background removal.

## Available Scripts

| Script | Description |
| :--- | :--- |
| `edit-image.sh` | Prompt-based image editing (Flux Kontext, GPT-4o, Midjourney, Qwen, and more) |
| `enhance-image.sh` | One-click operations: upscale, background removal, face swap, colorize, Ghibli style, product shots |
| `lipsync.sh` | Sync video lip movement to audio (Sync Labs, LatentSync, Creatify, Veed) |
| `video-effects.sh` | Video/image effects: Wan AI, face swap, dance, dress change, Luma modify/reframe |

## Quick Start

```bash
# Edit an image with a prompt
bash edit-image.sh --image-url "https://..." --prompt "add sunglasses" --model flux-kontext-pro

# Upscale an image
bash enhance-image.sh --op upscale --image-url "https://..."

# Remove background
bash enhance-image.sh --op background-remove --image-url "https://..."

# Lipsync a video
bash lipsync.sh --video-url "https://..." --audio-url "https://..." --model sync

# Apply dance effect
bash video-effects.sh --op dance --image-url "https://..." --audio-url "https://..."
```

## Common Flags

All scripts support: `--async`, `--json`, `--timeout N`, `--help`

## Requirements

- `MUAPI_KEY` environment variable (set via `.claude/skills/muapi-platform/setup.sh`)
- `curl`, `jq`, `python3`
