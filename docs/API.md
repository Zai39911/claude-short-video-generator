# API reference (`from shortgen import engine as Z`)

Canvas: `Z.W × Z.H` = 1080 × 1920 at `Z.FPS` = 30.
Safe area: x `Z.SAFE_X0` (108) to `Z.SAFE_X1` (972), width `Z.CW`. Nothing below `Z.SAFE_Y1` (1536).
Scene content should stay above `Z.SUB_TOP` (1270) so subtitles never overlap it.

## Pipeline
| Function | What it does |
|---|---|
| `Z.run(fns, lines, out_dir, name, hook=False)` | Whole pipeline. `python file.py sheet` stops after the preview sheet. Pass `hook=True` when scene 0 is `Z.hook_scene`. |
| `Z.make_voice(lines, out_dir, hook=False)` | Kokoro TTS → `voice.wav` + `timeline.json` (scene durations + cue times). `hook=True` starts the scene-0 voice almost instantly. |
| `Z.add_end_scene_voice(lines, idx, text=None)` | Adds the end-card sentence (default from `brand.json`). |
| `Z.contact_sheet(fns, timeline, out_dir, picks=None, hook=False)` | Stills at 75% of each scene (scene 0 at t=0 with `hook=True`), with the safe zone outlined → `sheet.png`. |
| `Z.render_all(fns, timeline, out_dir)` | One MP4 per scene. |
| `Z.finalize(out_dir, name)` | Joins the scenes, mixes voice + music, writes `<name>.mp4` and a `<name>_small.mp4` (<3.8 MB). |

## Scene function
```python
def scene(t, D, c):   # t: seconds into scene, D: scene length, c: [{'start','end','text'}, ...]
    fr = Z.new_frame()          # background + brand header (Z.new_frame(header=False) for none)
    ...
    Z.cue_subs(fr, t, c)        # subtitles
    return fr
```

## Drawing helpers
| Helper | Notes |
|---|---|
| `F(key, size)` | Fonts: `pb` Poppins Bold, `pm` Poppins Medium, `ib`/`is`/`im` Inter Bold/SemiBold/Medium, `mono`/`monor` code. |
| `Z.caption(fr, t, segs, y=310)` | Animated title; `segs = [(text, colour, font), ...]`. Auto-fits width. |
| `faded(fr, alpha, fn)` | Draw `fn(draw, frame)` with opacity. |
| `rich_line(d, cx, y, segs)` | Multi-colour centred text line. |
| `chip(d, cx, cy, text, font, fg, bg)` | Pill label. |
| `check(...)`, `cross(...)` | Tick and cross marks. |
| `Z.card(d, box)` | Rounded panel. |
| `Z.code_card(d, x, y, w, lines, typed, font, lh, fname)` | Code window with a typing effect. `lines = [[(text, colour), ...], ...]`. Returns `(positions, height)`. |
| `Z.highlight_token(d, pos, font, first, last, colour, k)` | Outline from token `first` to the end of token `last`. |
| `Z.browser(d, x, y, w, h, url)` | Browser mockup. Returns the inner box. |
| `Z.badge_good_bad(d, cx, cy, good, text)` | Green tick or red cross with a label. |
| `Z.end_scene(t, D, c, line1, line2, cta)` | Branded end card. |
| `Z.hook_scene(t, D, c, tag, lines, sub, icon, accent)` | Full-screen hook card for scene 0, visible from frame 0 (scroll-stopper + thumbnail). `lines = [[(word, colour), ...], ...]`, `tag` like `'STOP!'`, `icon='warn'` or `'cross'`, `accent` = `Z.RED`, `Z.ORANGE` or `Z.YELLOW`. See `examples/hook_wp_enqueue.py`. |
| `Z.warn_icon(d, cx, cy, s)`, `Z.cross_icon(d, cx, cy, s)` | Big warning triangle / round red X. |
| `dashed_rect`, `grad_rect`, `logo_mark` | Misc. |

Syntax colours: `Z.SYN['tag' | 'attr' | 'str' | 'ok' | 'com' | 'kw' | 'txt' | 'num']`.
Easing: `ease`, `ease_io`, `back`; timing: `prog(t, start, duration)` → 0..1.
Colours: `Z.WHITE, Z.MUTED, Z.CYAN (primary), Z.VIOLET (secondary), Z.GREEN, Z.RED, Z.YELLOW, Z.ORANGE, Z.HOT, Z.CARD, Z.CARD2, Z.INK`.
