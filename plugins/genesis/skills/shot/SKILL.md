---
name: shot
description: See a web page the way a visitor does - screenshots at desktop and phone width, frames of a hover, click or scroll, and a list of what moved, overflowed or failed. Use before and after any visual change, when the user describes something on screen without a picture, and to judge an animation.
---

# Look at a page

```bash
node "${CLAUDE_SKILL_DIR}/shot.mjs" <url | page.html | folder> [options]
```

It needs only Node 22 or newer and Chrome (set `CHROME_PATH` if it is not found). A file or a folder gets its own temporary server; a project with its own dev server needs that one running, so pass its URL.

| You want to know | Run |
|---|---|
| how it looks | `shot.mjs URL` (1440 and 390 wide, enough for most work); `--full` for the whole page; `--w 768` only when the question is about that width; `--dark` |
| why it jumps on hover or click | `shot.mjs URL --hover ".card"` or `--click "#open"` |
| how scrolling behaves | `shot.mjs URL --scroll 900 --scroll -900` (there and back) |
| whether a form or a menu works | `shot.mjs URL --type "#search" lamp --press Enter --click "#reset"`: steps run in order, each gets its own pictures and report |
| whether a slow animation is clean | add `--ms 2500` to record longer |
| what people with reduced motion get | `--reduced` |

What comes back:
- the paths of the PNG files. Open them with Read; the report alone does not count as looking.
- `*-frames.png`: up to 12 frames of the action with their times. Look at the first and the last ones for a flash of the old state, a stretched picture or a late neighbour.
- `moved or resized`: the largest shift of each box as `x y w h`. A neighbour in this list is usually the bug.
- what appeared and disappeared, sideways scroll, failed requests and console errors.

For a fix, run the same command before and after and compare the two reports. Behind a wallet or a login, or in a native app, use a browser or screen tool, or ask the user for a recording and say why.
