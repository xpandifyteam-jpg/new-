---
name: motion-canvas
description: Make code-driven animations with Motion Canvas (TypeScript generator functions, rendered from its browser editor). Use when the user asks for Motion Canvas, or for explainer-style animated diagrams, code walkthroughs or vector motion graphics where they prefer it over Remotion.
---

# Motion Canvas

Source: https://github.com/motion-canvas/motion-canvas (MIT). Docs:
https://motioncanvas.io/docs. Needs Node 16+.

For most marketing videos in this repo, Remotion (see `remotion-best-practices`)
or the Python frame renderer in `video-tools/` is the simpler path: both render
from the command line. Motion Canvas only renders from its browser editor, so
use it when the user asks for it.

## New project

```bash
npm init @motion-canvas@latest      # prompts: name, TypeScript, exporters
cd <project> && npm install
npm install --save-dev @motion-canvas/ffmpeg   # MP4 exporter (else image sequence)
npm start                           # editor at http://localhost:9000
```

Non-interactive scaffold: answer the prompts by piping input, or create the
files by hand (`package.json`, `vite.config.ts` with
`motionCanvas()` and `ffmpeg()` plugins, `src/project.ts`, `src/scenes/*.tsx`).

## Scene basics

```tsx
// src/scenes/intro.tsx
import {makeScene2D, Rect, Txt, Img} from '@motion-canvas/2d';
import {all, createRef, waitFor, easeOutCubic} from '@motion-canvas/core';

export default makeScene2D(function* (view) {
  view.fill('#0d0f14');
  const title = createRef<Txt>();
  view.add(<Txt ref={title} text="BEHIND THE ROAS" fill="white"
                fontFamily="Inter" fontWeight={900} fontSize={96} opacity={0} />);
  yield* all(title().opacity(1, 0.6), title().y(-40, 0.6, easeOutCubic));
  yield* waitFor(1.5);
});
```

```ts
// src/project.ts
import {makeProject} from '@motion-canvas/core';
import intro from './scenes/intro?scene';
export default makeProject({scenes: [intro]});
```

- Everything animates with `yield*`: `node().prop(target, seconds, easing)`.
- `all(...)` runs in parallel, `sequence(delay, ...)` staggers, `chain(...)` runs in order.
- `waitFor(s)` holds. `waitUntil('event')` creates a draggable timing marker in the editor.
- Coordinates are centred: (0,0) is the middle of the frame.
- Audio: set `audio: './voiceover.mp3'` in `makeProject` and use `waitUntil`
  events to sync.

## Resolution and 9:16

Set in the editor's Video Settings, or in `src/project.meta` (`shared.size`
`{x:1080,y:1920}`, `rendering.fps` 30, `rendering.exporter`
`@motion-canvas/ffmpeg`).

## Rendering headlessly

There is no render CLI. Start the editor and click **Render** in the Video
Settings tab using Playwright (pre-installed in cloud sessions):

```bash
npm start -- --port 9000 &   # wait until it serves
```

```js
// render.mjs  (node render.mjs)
import {chromium} from 'playwright';   // or createRequire if not resolvable
const browser = await chromium.launch();
const page = await browser.newPage();
await page.goto('http://localhost:9000/');
// Open the Video Settings tab, then click the Render button.
// Inspect the page first (page.content() / screenshot) to find the selectors
// for this version of the editor; they change between releases.
```

Output goes to `output/` (`project.mp4` with the ffmpeg exporter, or a PNG
sequence). Poll for the file and wait until its size stops changing before
closing the browser. Stop the dev server you started when done.
