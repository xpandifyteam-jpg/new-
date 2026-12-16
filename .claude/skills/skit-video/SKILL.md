---
name: skit-video
description: Build a short vertical (9:16) skit or ad video from a script, still images and optional audio, in the style of the "Behind the ROAS" episodes for Xpandify Scales - pixel-font dialogue captions, a title that stays at the top, dashboard and phone-call graphics, push-in camera moves and a dark end card. Use when the user sends a script plus images (and maybe a voiceover or music) and asks for a video like a reference or like the earlier episode.
---

# Skit / ad video from script + images

The working example is `video-tools/behind_the_roas_ep01.py` (output:
`edited/behind_the_roas_ep01.mp4`). It renders every frame with Pillow and
pipes them to ffmpeg, so it needs no GPU and no Node project.

## Workflow

1. **Study the reference** if the user sends one: duration, number of cuts
   (`ffmpeg -i ref.mp4 -vf "select='gt(scene,0.3)',showinfo" -f null -`), a
   contact sheet (`-vf "fps=1,scale=240:-1,tile=9x3"`), caption font and
   position, end card. Transcribe its audio with the `whisper` skill.
2. **Map script to shots.** For each scene list: time range, visual (which
   image, or a drawn graphic), dialogue lines with speaker, on-screen text.
   When the user's images do not cover a scene (a client, a team, a phone
   call), draw it as a graphic (dashboard, call card, notification) instead
   of inventing a person.
3. **Copy the example script** to `video-tools/<name>.py` and change the
   `CAPTIONS`, `MONTAGE` and `base_frame()` timeline, the title text and the
   end card.
4. **Render sample frames first** (`python3 script.py <imgs> video-tools/fonts f.png 12.5`)
   at 6-14 times, tile them into one contact sheet and look at it. Fix text
   overlaps before the full render.
5. **Full render** (`... out.mp4 0 40`), about 2 minutes for 40 s.
6. **Audio:** if the user sent audio, time the scenes to it (whisper word
   timings) and mux it with the `audio-editing` skill; otherwise leave the
   silent track and say so.

## Style rules (from the reference)

- 1080x1920, 30 fps, hard cuts, slow push-ins (zoom 1.0 -> 1.12 per shot).
- Title stays at the top in small white Inter SemiBold over a dark gradient.
- Dialogue: Press Start 2P pixel font, ALL CAPS, white with a black outline,
  centred around y=1180; a small gold speaker tag above. Over busy graphics,
  put captions on a dark rounded box near the bottom (y about 1600).
- Pixel font has no `₹`; the example renders it from Inter Black as a fallback.
- On-screen text from the script: big Inter Black words in coloured boxes.
- End card: blur and darken the last shot, brand name big, tagline smaller.

## Fonts

Press Start 2P (OFL) is committed at `video-tools/fonts/PressStart2P.ttf`;
pass `video-tools/fonts` as the fonts directory.
Inter is installed at `/usr/share/fonts/opentype/inter/`.

## Honesty rules for ads

- Never invent performance numbers (ROAS, sales, CTR). Use qualitative labels
  ("Climbing", "Up") unless the user gives real figures.
- If the user's product photos appear as "bad ads", point it out so they can
  confirm the client is fine with it.
- To make still people move or talk, offer the `wan-video` skill (GPU needed)
  or a connected image-to-video tool, and check cost with the user first.
