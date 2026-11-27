---
name: claude-short-video-generator
description: Write and render an animated coding short video (YouTube Shorts, TikTok, Instagram & Facebook Reels, 1080x1920) with voiceover and captions using the claude-short-video-generator repo.
---

# Claude Short Video Generator — skill

Use this when the user asks for a short vertical video that explains a coding tip (CSS, HTML, JavaScript, PHP, WordPress, Python, ...).

## Setup (once)
1. Clone `https://github.com/Zai39911/claude-short-video-generator` (or use the copy the user gave you) and `pip install -r requirements.txt`. Make sure `ffmpeg` is on PATH.
2. If the user has a brand, copy `brand.example.json` to `brand.json` and fill it in. Otherwise the default "DevShorts" brand is used.

## Make a video
1. **Facts first.** Verify every technical claim (syntax, versions, browser support, dates) against official docs (MDN, php.net, python.org, developer.wordpress.org, ...). Never invent numbers.
2. Copy `examples/_template.py` to `examples/<topic>.py`. Use `examples/css_clamp.py` as the reference for a full, polished video.
3. Write `LINES = [(scene, spoken, subtitle), ...]`:
   - 4–5 scenes plus the end card, 35–60 s total, 1–3 short sentences per scene.
   - Spell tricky words in the *spoken* text ("C S S", "P H P", "J S O N", "seven point one") and keep normal spelling in the subtitle.
   - End with `LINES = Z.add_end_scene_voice(LINES, last_index)`.
4. Write one function per scene `def sN(t, D, c)` that returns a frame:
   - Start with `fr = Z.new_frame()` and a title from `Z.caption(...)` (it auto-fits the width).
   - Content goes between y 380 and `Z.SUB_TOP` (1270), x from `Z.SAFE_X0` to `Z.SAFE_X1`. **Nothing below y 1536.**
   - Use `Z.code_card` for code (≤30 chars per line at mono 40, ≤36 at mono 34), `Z.highlight_token` or `chip` to point at the key part, `Z.browser` for page demos, and `check`/`cross` for good and bad.
   - Time animations from cue starts `c[i]['start']`, so visuals match the narration.
   - Finish with `Z.cue_subs(fr, t, c)`. The last scene is `Z.end_scene`.
5. Run `python examples/<topic>.py sheet` and **look at** `out/<topic>/sheet.png`. Fix overlaps or overflow, then repeat.
6. Run `python examples/<topic>.py` and spot-check 2–3 frames of the final MP4.
7. Give the user the MP4 plus a suggested title (≤70 chars), description, hashtags and tags.

## Don'ts
- Don't upload or post anywhere unless the user explicitly asks and a proper tool is available. For daily scheduling on YouTube, TikTok and Facebook, use `skills/daily-autopost/SKILL.md`.
- Don't use other people's logos, characters, music or footage.
- Don't put anything in the bottom 20% of the frame.
