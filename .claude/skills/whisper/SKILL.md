---
name: whisper
description: Transcribe speech in audio or video with OpenAI Whisper, with word-level timestamps. Use to get the words and timings of a voiceover, interview or reference video, to time captions or scene cuts to speech, to make SRT/VTT subtitle files, or to translate speech to English.
---

# Whisper (speech to text)

OpenAI Whisper runs locally (`pip install openai-whisper`; needs `ffmpeg`).
Models download on first use from `openaipublic.azureedge.net` into
`~/.cache/whisper`. In a cloud session that host must be on the environment's
allowed list; the `new-` environment for this repo already allows it.

## Install check

```bash
python3 -c "import whisper" 2>/dev/null || pip install -q openai-whisper
```

## Pick a model

| Model | Size | Use |
|---|---|---|
| `base` | 140 MB | Quick drafts, clear English speech. ~7 s for a 30 s clip on CPU |
| `small` | 460 MB | Default for captions you will publish |
| `medium` | 1.5 GB | Accents, Hinglish, noisy audio, music under the voice |
| `turbo` | 1.6 GB | Near large quality, faster; no translate task |

On CPU always pass `fp16=False` (or `--fp16 False`).

## Transcribe with word timings (Python)

```python
import json, whisper
m = whisper.load_model("small")
r = m.transcribe("input.mp4", fp16=False, word_timestamps=True,
                 language="en")          # omit language to auto-detect
for s in r["segments"]:
    print(f"{s['start']:6.2f}-{s['end']:6.2f} {s['text'].strip()}")
json.dump(r, open("transcript.json", "w"), ensure_ascii=False, indent=1)
```

Each segment has `words: [{word, start, end, probability}]` when
`word_timestamps=True`. Use those for caption timing and to cut a scene on a
spoken line.

## Subtitle files (CLI)

```bash
whisper input.mp4 --model small --fp16 False --output_format srt --output_dir subs
whisper input.mp4 --model small --fp16 False --task translate   # any language -> English
```

Formats: `txt`, `srt`, `vtt`, `tsv`, `json`, `all`.

## Burn subtitles into a video

```bash
ffmpeg -i input.mp4 -vf "subtitles=subs/input.srt:force_style='FontName=Inter,FontSize=14,Outline=2,Alignment=2,MarginV=60'" -c:a copy out.mp4
```

## Tips

- Hindi or Hinglish: pass `language="hi"` for Devanagari, or `language="en"` to
  get romanised words; check which the user wants on screen.
- Music under the voice lowers accuracy. Extract and clean the voice first:
  `ffmpeg -i in.mp4 -vn -ac 1 -ar 16000 -af "highpass=f=80,lowpass=f=8000" voice.wav`.
- Check names and brand words (e.g. "Xpandify", "ROAS") by hand: Whisper often
  misspells them. Pass `initial_prompt="Xpandify Scales, ROAS, Meta Ads"` to bias it.
- For Remotion caption components, see the `remotion-captions` skill.
