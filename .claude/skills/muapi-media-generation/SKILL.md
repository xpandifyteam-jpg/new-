---
name: muapi-media-generation
version: 0.1.0
description: Generate AI images, videos, music, and audio from the terminal via muapi.ai — supports 100+ models including Flux, Midjourney v7, Kling 3.0, Veo3, and Suno V5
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


# 🎨 MuAPI Media Generation

**Schema-driven generation primitives for images, videos, and audio.**

Generate professional-grade media directly from the terminal using 100+ state-of-the-art AI models. All scripts are powered by `schema_data.json` for dynamic model and endpoint resolution.

## Available Scripts

| Script | Description | Default Model |
| :--- | :--- | :--- |
| `generate-image.sh` | Text-to-image generation | `flux-dev` |
| `generate-video.sh` | Text-to-video generation | `minimax-pro` |
| `image-to-video.sh` | Animate a static image into video | `kling-pro` |
| `create-music.sh` | Music creation, remix, extend, text/video-to-audio | Suno V5 |
| `upload.sh` | Upload local files to CDN for use with other skills | — |

## Quick Start

```bash
# Generate an image
bash generate-image.sh --prompt "a sunset over mountains" --model flux-dev --view

# Generate a video
bash generate-video.sh --prompt "ocean waves at golden hour" --model minimax-pro --view

# Animate an image
bash image-to-video.sh --image-url "https://..." --prompt "camera slowly pans right" --model kling-pro

# Create music
bash create-music.sh --style "lo-fi hip hop" --prompt "chill beats for studying"

# Upload a local file
bash upload.sh --file ./my-image.jpg
```

## Common Flags

All scripts support: `--async`, `--view`, `--json`, `--timeout N`, `--help`

## Requirements

- `MUAPI_KEY` environment variable (set via `.claude/skills/muapi-platform/setup.sh`)
- `curl`, `jq`, `python3`
