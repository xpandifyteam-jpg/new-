---
name: wan-video
description: Generate AI video with Alibaba's Wan2.1 open models (text-to-video, image-to-video, first/last-frame-to-video, VACE editing) using its generate.py. Use when asked to animate a still image, generate a shot from a prompt, or run Wan2.1, and to check whether the machine can run it at all.
---

# Wan2.1 video generation

Source: https://github.com/Wan-Video/Wan2.1 (Apache-2.0).

## First: can this machine run it?

Wan2.1 needs an NVIDIA GPU with CUDA and the model weights.

```bash
nvidia-smi || echo "NO GPU: Wan2.1 cannot run here"
```

| Task | Model | Min VRAM | Notes |
|---|---|---|---|
| `t2v-1.3B` | Wan2.1-T2V-1.3B | ~8 GB | 480p only (`832*480`, `480*832`), use `--offload_model True --t5_cpu` |
| `t2v-14B`, `i2v-14B`, `flf2v-14B` | 14B models | ~40-80 GB | 720p; multi-GPU with `torchrun` + `--dit_fsdp --t5_fsdp --ulysses_size N` |

Cloud sessions for this repo have **no GPU**. Do not try to install or run
Wan2.1 there. Instead tell the user, and offer either:
- running it on their own GPU machine or a rented GPU (RunPod, etc.) with the
  commands below, or
- an image-to-video tool that is connected to the session (for example the
  Higgsfield connector), after checking credit cost with the user.

## Setup (on a GPU machine)

```bash
git clone https://github.com/Wan-Video/Wan2.1.git && cd Wan2.1
pip install -r requirements.txt            # torch >= 2.4
pip install "huggingface_hub[cli]"
huggingface-cli download Wan-AI/Wan2.1-I2V-14B-480P --local-dir ./Wan2.1-I2V-14B-480P
```

## Commands

Sizes use `*`, not `x`: `--size 1280*720` (`1280x720` is rejected).
Vertical 9:16 for Reels/TikTok: `720*1280` (14B) or `480*832` (1.3B).
`--frame_num` must be 4n+1 (default 81 = ~5 s at 16 fps).

```bash
# Text to video, small model, vertical
python generate.py --task t2v-1.3B --size 480*832 --ckpt_dir ./Wan2.1-T2V-1.3B \
  --offload_model True --t5_cpu --sample_shift 8 --sample_guide_scale 6 \
  --prompt "..." --save_file shot01.mp4

# Animate a still image (aspect follows the image; --size sets max area)
python generate.py --task i2v-14B --size 832*480 --ckpt_dir ./Wan2.1-I2V-14B-480P \
  --image shots/01.png --prompt "the man turns to the camera and smiles, office background, subtle camera push-in" \
  --save_file shot01.mp4

# First and last frame
python generate.py --task flf2v-14B --size 1280*720 --ckpt_dir ./Wan2.1-FLF2V-14B-720P \
  --first_frame a.png --last_frame b.png --prompt "..."
```

Useful flags: `--base_seed N` (repeatable results), `--sample_steps` (default
50 t2v / 40 i2v; lower for drafts), `--use_prompt_extend` (needs a local Qwen
model or a DashScope API key).

## Known bugs in generate.py (seen in this user's copy)

- Local Qwen prompt extension with `flf2v` sets `is_vl` only for `i2v`, so the
  frames are ignored. Fix: `is_vl="i2v" in args.task or "flf2v" in args.task`.
- Passing only one of `--first_frame` / `--last_frame` silently replaces both
  with the example images. Always pass both.
- VACE with no `--prompt` replaces your `--src_video/--src_mask/--src_ref_images`
  with the examples. Always pass a prompt.
- VACE prompt extension calls `prompt_expander.forward(...)`; check that method
  exists before using `--use_prompt_extend` with VACE.

## Prompting

Describe subject, action, setting, lighting and camera in one paragraph. For
image-to-video, describe only the motion and camera, not what is already in the
image. Keep each shot 2-5 s and cut them together with ffmpeg or Remotion.
