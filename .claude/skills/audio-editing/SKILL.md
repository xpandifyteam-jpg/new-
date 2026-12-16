---
name: audio-editing
description: Edit audio from the command line the way you would in Audacity - trim, fade, normalise loudness, remove noise and hum, change speed or pitch, mix a voiceover over music with ducking, and lay audio under a video. Use for any voiceover, music or sound-effect work, including when the user mentions Audacity.
---

# Audio editing (Audacity-style, with ffmpeg)

Audacity (https://github.com/audacity/audacity) is a desktop app with a
window; it cannot run in a headless cloud session. Do the same edits with
`ffmpeg`, which is installed. If the user wants an Audacity project file, say
that this is not possible here and give them the edited audio instead.

Always inspect first:

```bash
ffprobe -v error -show_entries format=duration:stream=codec_name,sample_rate,channels -of compact in.wav
ffmpeg -i in.wav -af volumedetect -f null - 2>&1 | grep -E "mean_volume|max_volume"
```

Silent audio reads about -91 dB.

## Audacity menu item -> ffmpeg

| Audacity | ffmpeg |
|---|---|
| Trim / select region | `-ss 12.5 -to 40 -i in.wav` |
| Fade in / out | `-af "afade=t=in:d=0.5,afade=t=out:st=29.5:d=0.5"` |
| Normalize / Loudness (social video) | `-af loudnorm=I=-14:TP=-1.5:LRA=11` |
| Amplify | `-af volume=3dB` |
| Noise reduction | `-af afftdn=nf=-25` (stronger: `nf=-35`) |
| Hum removal (50 Hz India/EU) | `-af "highpass=f=80,bandreject=f=50:w=5"` |
| Compressor | `-af acompressor=threshold=-18dB:ratio=3:attack=10:release=200` |
| Change tempo (keep pitch) | `-af atempo=1.1` (0.5-2.0; chain for more) |
| Change pitch (keep tempo) | `-af "asetrate=SR*1.06,aresample=SR,atempo=1/1.06"` (SR = input sample rate from ffprobe, e.g. 48000) |
| Truncate silence | `-af silenceremove=start_periods=1:stop_periods=-1:stop_duration=0.4:stop_threshold=-40dB` |
| Mono / stereo | `-ac 1` / `-ac 2` |
| Export MP3 / WAV | `-c:a libmp3lame -q:a 2 out.mp3` / `-c:a pcm_s16le out.wav` |

## Voiceover clean-up chain

```bash
ffmpeg -i vo_raw.m4a -af "highpass=f=80,afftdn=nf=-25,acompressor=threshold=-18dB:ratio=3,loudnorm=I=-16:TP=-1.5" -ar 48000 vo.wav
```

## Voiceover over music, music ducks under the voice

```bash
ffmpeg -i vo.wav -i music.mp3 -filter_complex "
[1:a]volume=0.5[m];
[m][0:a]sidechaincompress=threshold=0.03:ratio=8:attack=20:release=300[duck];
[duck][0:a]amix=inputs=2:duration=first:normalize=0,loudnorm=I=-14:TP=-1.5[a]" \
-map "[a]" mix.wav
```

## Put audio under a video

```bash
# Replace the video's audio; cut to the shorter one; fade the end
ffmpeg -i video.mp4 -ss 15 -i song.mp3 -map 0:v -map 1:a -c:v copy \
  -af "afade=t=out:st=38:d=2,loudnorm=I=-14:TP=-1.5" -c:a aac -b:a 192k -shortest out.mp4
```

`-ss 15` before the song input starts the music at 0:15. Set the fade start
to the video length minus the fade duration.

## Sound effects at exact times

```bash
ffmpeg -i video.mp4 -i whoosh.wav -filter_complex "[1:a]adelay=4200|4200[s];[0:a][s]amix=inputs=2:normalize=0[a]" -map 0:v -map "[a]" -c:v copy out.mp4
```

`adelay` is in milliseconds per channel.

Find timings for cuts from speech with the `whisper` skill.
