"""shortgen engine: 1080x1920 animated coding Shorts with Kokoro voiceover,
word-reveal subtitles, soft music and your own brand. Bottom 20% is always kept empty
(UI safe zone for YouTube Shorts, TikTok, Instagram & Facebook Reels).

Typical use (see docs/API.md and examples/):
    from shortgen import engine as Z
    LINES = [(scene_idx, "spoken text", "subtitle text"), ...]
    TL = Z.make_voice(LINES, OUT)                  # -> timeline (per-scene durations + cues)
    def s1(t, D, c): fr = Z.new_frame(); ...; Z.cue_subs(fr, t, c); return fr
    Z.render_all([s1, s2, ..., Z.end_scene], TL, OUT)
    full, small = Z.finalize(OUT, 'My_Short')
"""
import os, sys, json, math, shutil, subprocess, wave, urllib.request
from functools import lru_cache
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter

W, H, FPS = 1080, 1920, 30
SAFE_X0, SAFE_X1, SAFE_Y1 = 108, 972, 1536          # keep everything inside; bottom 20% empty
CW = SAFE_X1 - SAFE_X0

# ---------- palette ----------
BG1 = (9, 13, 28); BG2 = (20, 14, 44)
CYAN = (34, 211, 238); VIOLET = (139, 92, 246); RED = (244, 63, 94)
GREEN = (34, 197, 94); WHITE = (241, 245, 249); MUTED = (148, 163, 184)
CARD = (15, 23, 42); CARD2 = (30, 41, 59); YELLOW = (250, 204, 21)
ORANGE = (253, 186, 116); HOT = (249, 115, 22); PINK = (244, 114, 182); GREY = (100, 116, 139); LGREEN = (134, 239, 172)
INK = (2, 6, 18)

# ---------- brand config (brand.json next to your script, or SHORTGEN_BRAND=path) ----------
BRAND = {
    'name_left': 'Dev', 'name_right': 'Shorts',      # two-tone wordmark
    'logo_letter': 'D',
    'primary': '#22D3EE', 'secondary': '#8B5CF6',     # logo gradient + accents
    'end_line1': 'Follow for daily coding tips',
    'end_line2': 'CSS  \u2022  HTML  \u2022  PHP  \u2022  JavaScript',
    'end_cta': 'Subscribe',
    'end_voice': 'Follow for more daily coding tips.',
    'voice': 'af_heart', 'speed': 1.0,
}

def _hex(c): c = c.lstrip('#'); return tuple(int(c[i:i + 2], 16) for i in (0, 2, 4))

def load_brand(path=None):
    """Merge brand.json (or SHORTGEN_BRAND) into BRAND and refresh accent colours."""
    global CYAN, VIOLET
    path = path or os.environ.get('SHORTGEN_BRAND') or os.path.join(os.getcwd(), 'brand.json')
    if os.path.exists(path):
        BRAND.update(json.load(open(path, encoding='utf-8')))
    CYAN, VIOLET = _hex(BRAND['primary']), _hex(BRAND['secondary'])
    return BRAND
load_brand()

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FONT_DIR = os.path.join(ROOT, 'assets', 'fonts')
FONTS = {
    'pb': 'Poppins-Bold.ttf', 'pm': 'Poppins-Medium.ttf',
    'ib': 'Inter-Bold.otf', 'is': 'Inter-SemiBold.otf', 'im': 'Inter-Medium.otf', 'ir': 'Inter-Medium.otf',
    'mono': 'DejaVuSansMono-Bold.ttf', 'monor': 'DejaVuSansMono.ttf',
}
_FALLBACK = 'DejaVuSansMono-Bold.ttf'

@lru_cache(None)
def F(k, s):
    """Font by key ('pb' Poppins Bold, 'is' Inter SemiBold, 'mono' code ...) or by path."""
    name = FONTS.get(k, k)
    for p in (os.path.join(FONT_DIR, name), name):
        try: return ImageFont.truetype(p, int(s))
        except OSError: pass
    return ImageFont.truetype(os.path.join(FONT_DIR, _FALLBACK), int(s))

# ---------- easing ----------
def clamp(x, a=0.0, b=1.0): return max(a, min(b, x))
def ease(x): x = clamp(x); return 1 - (1 - x) ** 3
def ease_io(x): x = clamp(x); return x * x * (3 - 2 * x)
def back(x):
    x = clamp(x); c1 = 1.70158; c3 = c1 + 1
    return 1 + c3 * (x - 1) ** 3 + c1 * (x - 1) ** 2
def prog(t, s, d): return clamp((t - s) / d)
def mix(a, b, k): return tuple(int(a[i] + (b[i] - a[i]) * k) for i in range(3))

# ---------- background ----------
def _make_bg():
    g = Image.new('RGB', (1, H))
    for y in range(H): g.putpixel((0, y), mix(BG1, BG2, y / H))
    bg = g.resize((W, H))
    glow = Image.new('RGB', (W, H), (0, 0, 0)); d = ImageDraw.Draw(glow)
    d.ellipse((-300, -200, 600, 700), fill=(10, 60, 80)); d.ellipse((500, 1300, 1400, 2200), fill=(50, 25, 95))
    glow = glow.filter(ImageFilter.GaussianBlur(220))
    bg = Image.fromarray(np.clip(np.asarray(bg, 'int16') + np.asarray(glow, 'int16'), 0, 255).astype('uint8'))
    d = ImageDraw.Draw(bg)
    for y in range(40, H, 60):
        for x in range(30, W, 60): d.point((x, y), fill=(40, 48, 72))
    return bg
BG = _make_bg()

# ---------- drawing helpers ----------
def faded(frame, alpha, fn):
    """Draw fn(draw, frame) with opacity alpha."""
    if alpha <= 0.003: return
    if alpha >= 0.997: fn(ImageDraw.Draw(frame), frame); return
    tmp = frame.copy(); fn(ImageDraw.Draw(tmp), tmp)
    frame.paste(Image.blend(frame, tmp, alpha))

def rich_width(segs): return sum(f.getlength(s) for s, c, f in segs)
def rich_line(d, cx, y, segs):
    """segs = [(text, color, font), ...] centred at cx, baseline y."""
    x = cx - rich_width(segs) / 2
    for s, c, f in segs:
        d.text((x, y), s, font=f, fill=c, anchor='ls'); x += f.getlength(s)

def chip(d, cx, cy, text, font, fg, bg, padx=26, pady=14, outline=None):
    tw = font.getlength(text); bb = font.getbbox('Hg'); th = bb[3] - bb[1]
    box = (cx - tw / 2 - padx, cy - th / 2 - pady, cx + tw / 2 + padx, cy + th / 2 + pady)
    d.rounded_rectangle(box, radius=(box[3] - box[1]) / 2, fill=bg, outline=outline, width=3 if outline else 0)
    d.text((cx, cy), text, font=font, fill=fg, anchor='mm'); return box

def check(d, cx, cy, s, color, w=8):
    d.line((cx - s * .5, cy, cx - s * .12, cy + s * .38, cx + s * .55, cy - s * .4), fill=color, width=w, joint='curve')
def cross(d, cx, cy, s, color, w=8):
    d.line((cx - s / 2, cy - s / 2, cx + s / 2, cy + s / 2), fill=color, width=w)
    d.line((cx - s / 2, cy + s / 2, cx + s / 2, cy - s / 2), fill=color, width=w)

def dashed_rect(d, box, color, w=4, dash=18, gap=12):
    x0, y0, x1, y1 = box
    for (a, b, fixed, horiz) in ((x0, x1, y0, 1), (x0, x1, y1, 1), (y0, y1, x0, 0), (y0, y1, x1, 0)):
        p = a
        while p < b:
            q = min(p + dash, b)
            d.line((p, fixed, q, fixed) if horiz else (fixed, p, fixed, q), fill=color, width=w); p += dash + gap

def grad_rect(size, c1, c2, radius=0):
    w, h = max(int(size[0]), 1), max(int(size[1]), 1)
    g = Image.new('RGB', (2, 2)); g.putpixel((0, 0), c1); g.putpixel((1, 1), c2)
    g.putpixel((1, 0), mix(c1, c2, .5)); g.putpixel((0, 1), mix(c1, c2, .5))
    g = g.resize((w, h), Image.BILINEAR)
    m = Image.new('L', (w, h), 0); ImageDraw.Draw(m).rounded_rectangle((0, 0, w - 1, h - 1), radius=radius, fill=255)
    return g, m

def logo_mark(frame, x, y, s):
    g, m = grad_rect((s, s), CYAN, VIOLET, radius=int(s * .26))
    frame.paste(g, (int(x), int(y)), m)
    ImageDraw.Draw(frame).text((x + s / 2, y + s / 2 + s * .03), BRAND['logo_letter'], font=F('pb', int(s * .66)), fill=WHITE, anchor='mm')

def wordmark(size):
    return [(BRAND['name_left'], WHITE, F('pb', size)), (BRAND['name_right'], CYAN, F('pb', size))]

def brand_header(frame):
    d = ImageDraw.Draw(frame); s = 58; segs = wordmark(40); tw = rich_width(segs)
    x = W / 2 - (s + 16 + tw) / 2
    logo_mark(frame, x, 92, s)
    rich_line(d, x + s + 16 + tw / 2, 136, segs)

def new_frame(header=True):
    fr = BG.copy()
    if header: brand_header(fr)
    return fr

def caption(fr, t, segs, y=310, start=.1):
    """Scene title that slides/fades in. segs like rich_line."""
    segs = fit_segs(segs, CW)
    k = ease(prog(t, start, .45))
    faded(fr, k, lambda d, f: rich_line(d, W / 2, y + (1 - k) * 30, segs))

def fit_segs(segs, maxw):
    """Shrink a rich line's fonts so it fits maxw (keeps titles inside the safe zone)."""
    w = rich_width(segs)
    if w <= maxw: return segs
    s = maxw / w
    return [(tx, c, ImageFont.truetype(f.path, max(10, int(f.size * s)))) for tx, c, f in segs]

def card(d, box, outline=(51, 65, 85), fill=CARD, r=26):
    d.rounded_rectangle(box, radius=r, fill=fill, outline=outline, width=2)

# ---------- code card ----------
SYN = dict(tag=PINK, attr=CYAN, str=ORANGE, ok=LGREEN, com=GREY, kw=VIOLET, txt=WHITE, num=YELLOW)

def code_len(lines): return sum(len(s) for l in lines for s, c in l)

def code_card(d, x0, y0, w, lines, typed=10**9, font=None, lh=56, fname='index.html'):
    """lines = [[(text, color), ...], ...]. Types out `typed` chars. Returns (positions, height).
    positions: list of (token_text, x, baseline_y) for highlighting."""
    font = font or F('mono', 40)
    h = 90 + lh * len(lines) + 40
    d.rounded_rectangle((x0, y0, x0 + w, y0 + h), radius=26, fill=(13, 17, 33), outline=(51, 65, 85), width=3)
    for i, c in enumerate([(248, 113, 113), (250, 204, 21), (74, 222, 128)]):
        d.ellipse((x0 + 28 + i * 34, y0 + 26, x0 + 50 + i * 34, y0 + 48), fill=c)
    d.text((x0 + w - 32, y0 + 37), fname, font=F('im', 24), fill=MUTED, anchor='rm')
    d.line((x0, y0 + 74, x0 + w, y0 + 74), fill=CARD2, width=2)
    left = typed; ly = y0 + 104 + lh * .7; pos = []; cur = None
    for line in lines:
        x = x0 + 40
        for s, c in line:
            part = s[:max(left, 0)]; left -= len(s)
            if part:
                d.text((x, ly), part, font=font, fill=c, anchor='ls'); cur = (x + font.getlength(part), ly)
            pos.append((s, x, ly)); x += font.getlength(s)
        ly += lh
    if cur and typed < code_len(lines):
        d.rectangle((cur[0] + 3, cur[1] - lh * .7, cur[0] + 8, cur[1] + 4), fill=CYAN)
    return pos, h

def highlight_token(d, pos, font, first, last, color, k=1.0, pad=10, lh=56):
    """Outline from token `first` to end of token `last` (texts as in code lines)."""
    p = [q for q in pos if q[0] in (first, last)]
    if len(p) < 2 or k <= 0: return
    x0 = p[0][1] + font.getlength(p[0][0]) - font.getlength(p[0][0].lstrip()) - pad
    x1 = p[1][1] + font.getlength(p[1][0]) + pad; y = p[0][2]
    d.rounded_rectangle((x0, y - lh * .72, x0 + (x1 - x0) * k, y + lh * .22), radius=10, outline=color, width=4)

# ---------- browser mock ----------
def browser(d, x0, y0, w, h, url='example.com'):
    d.rounded_rectangle((x0, y0, x0 + w, y0 + h), radius=28, fill=(15, 23, 42), outline=(51, 65, 85), width=3)
    for i, c in enumerate([(248, 113, 113), (250, 204, 21), (74, 222, 128)]):
        d.ellipse((x0 + 26 + i * 32, y0 + 24, x0 + 46 + i * 32, y0 + 44), fill=c)
    d.rounded_rectangle((x0 + 150, y0 + 16, x0 + w - 30, y0 + 52), radius=18, fill=CARD2)
    d.text((x0 + (w + 120) / 2, y0 + 34), url, font=F('im', 24), fill=MUTED, anchor='mm')
    return (x0 + 24, y0 + 72, x0 + w - 24, y0 + h - 24)

def badge_good_bad(d, cx, cy, good, text):
    col = GREEN if good else RED
    d.ellipse((cx - 34, cy - 34, cx + 34, cy + 34), fill=col)
    (check if good else cross)(d, cx, cy, 30, WHITE, 7)
    d.text((cx + 52, cy), text, font=F('pb', 38), fill=col, anchor='lm')

# ---------- subtitles ----------
def cue_subs(fr, t, cues):
    """Shows the cue being spoken (bottom box ends at y=1492, above the safe zone).
    Words light up as they are spoken."""
    cur = None
    for i, c in enumerate(cues):
        nxt = cues[i + 1]['start'] if i + 1 < len(cues) else 1e9
        if c['start'] - .12 <= t < nxt - .05: cur = c
    if cur is None: return
    words = cur['text'].split(); font = F('is', 44); maxw = CW - 70
    lines, ln = [], []
    for w_ in words:
        if font.getlength(' '.join(ln + [w_])) > maxw and ln: lines.append(ln); ln = [w_]
        else: ln.append(w_)
    lines.append(ln)
    d0 = max(cur['end'] - cur['start'], .3)
    shown = len(words) * clamp((t - cur['start'] + .1) / (d0 * .9))
    a = ease(prog(t, cur['start'] - .12, .2))
    def fn(d, f):
        lh = 62; bh = lh * len(lines) + 40; y1 = 1492; y0 = y1 - bh
        bw = max(font.getlength(' '.join(l)) for l in lines) + 70; bx = int(W / 2 - bw / 2)
        ov = Image.new('RGB', (int(bw), int(bh)), INK)
        reg = f.crop((bx, int(y0), bx + int(bw), int(y0) + int(bh)))
        m = Image.new('L', ov.size, 0); ImageDraw.Draw(m).rounded_rectangle((0, 0, ov.size[0] - 1, ov.size[1] - 1), radius=26, fill=255)
        f.paste(Image.blend(reg, ov, .78), (bx, int(y0)), m)
        idx = 0
        for li, l in enumerate(lines):
            lw = font.getlength(' '.join(l)); x = W / 2 - lw / 2; yy = y0 + 20 + li * lh + lh / 2
            for w_ in l:
                k = clamp(shown - idx)
                d.text((x, yy), w_, font=font, fill=WHITE if k >= 1 else mix((90, 100, 120), WHITE, k), anchor='lm')
                x += font.getlength(w_ + ' '); idx += 1
    faded(fr, a, fn)

SUB_TOP = 1270   # keep scene content above this when a 3-line subtitle shows (4 lines -> 1206)

# ---------- hook card (scene 0: scroll-stopper + thumbnail/cover) ----------
@lru_cache(None)
def _hook_bg(accent):
    """Background with a strong red/orange glow behind the hook text."""
    glow = Image.new('RGB', (W, H), (0, 0, 0)); d = ImageDraw.Draw(glow)
    d.ellipse((60, 380, 1020, 1180), fill=accent)
    d.ellipse((240, 820, 840, 1380), fill=HOT)
    glow = glow.filter(ImageFilter.GaussianBlur(190))
    a = np.asarray(BG, 'int16') + (np.asarray(glow, 'int16') * .42).astype('int16')
    return Image.fromarray(np.clip(a, 0, 255).astype('uint8'))

def warn_icon(d, cx, cy, s, color=YELLOW):
    """Warning triangle with an exclamation mark."""
    h = s * .87
    pts = [(cx, cy - h / 2), (cx + s / 2, cy + h / 2), (cx - s / 2, cy + h / 2)]
    d.polygon(pts, fill=color, outline=INK, width=8)
    d.rounded_rectangle((cx - s * .055, cy - h * .2, cx + s * .055, cy + h * .2), radius=int(s * .05), fill=INK)
    d.ellipse((cx - s * .065, cy + h * .27, cx + s * .065, cy + h * .27 + s * .13), fill=INK)

def cross_icon(d, cx, cy, s, color=RED):
    """Big round red X."""
    d.ellipse((cx - s / 2, cy - s / 2, cx + s / 2, cy + s / 2), fill=color, outline=INK, width=8)
    cross(d, cx, cy, s * .42, WHITE, max(8, int(s * .1)))

def hook_scene(t, D, c, tag='STOP!', lines=(), sub=None, icon='warn', accent=RED, size=128, subs=False):
    """Full-screen hook card for scene 0. Fully visible at t=0 (no fade-in), so it works as the
    scroll-stopper and as the thumbnail/cover. Use with Z.run(..., hook=True).
    lines = [[(word_text, color), ...], ...]  1-3 lines, 3-8 words total; colour one word RED and/or YELLOW.
    tag: 'STOP!' | 'WARNING' | "DON'T DO THIS" | 'NEVER DO THIS'.  icon: 'warn' | 'cross'.
    accent: RED, ORANGE (rendered as a punchier HOT orange) or YELLOW."""
    if accent == ORANGE: accent = HOT
    fr = _hook_bg(accent).copy(); brand_header(fr); d = ImageDraw.Draw(fr)
    pulse = 1 + .045 * math.sin(t * 2 * math.pi / 1.1)
    cf = F('pb', int(46 * pulse)); fg = INK if accent == YELLOW else WHITE
    chip(d, W / 2, 330, tag, cf, fg, accent, padx=int(40 * pulse), pady=int(18 * pulse), outline=INK)
    n = len(lines); lh = int(size * 1.12)
    y = 470 + lh * .8 + (3 - n) * lh * .35
    for line in lines:
        sz = size; txt = ''.join(w for w, _ in line)
        while F('pb', sz).getlength(txt) > CW - 20 and sz > 60: sz -= 4
        f = F('pb', sz); x = W / 2 - f.getlength(txt) / 2
        for w, col in line:
            d.text((x, y), w, font=f, fill=col, anchor='ls', stroke_width=max(6, sz // 16), stroke_fill=(0, 0, 0))
            x += f.getlength(w)
        y += lh
    if sub:
        d.text((W / 2, y + 10), sub, font=F('pb', 52), fill=YELLOW, anchor='ms', stroke_width=5, stroke_fill=(0, 0, 0))
        y += 80
    s = int(200 * pulse); cy = max(y + 40 + 200 / 2, 1150)
    cy = min(cy, SUB_TOP - 95 if subs else 1380)
    if icon == 'warn': warn_icon(d, W / 2, cy, s, YELLOW)
    else: cross_icon(d, W / 2, cy, s, RED if accent == YELLOW else accent)
    if subs: cue_subs(fr, t, c)
    return fr

# ---------- end card ----------
def end_scene(t, D, c, line1=None, line2=None, cta=None):
    """Branded end card. Texts default to brand.json values."""
    line1 = line1 or BRAND['end_line1']; line2 = line2 or BRAND['end_line2']; cta = cta or BRAND['end_cta']
    fr = new_frame(header=False)
    b = back(prog(t, .05, .5))
    if b > 0:
        s = max(int(190 * b), 8); logo_mark(fr, W / 2 - s / 2, 450 + (190 - s) / 2, s)
    k = ease(prog(t, .25, .4))
    faded(fr, k, lambda d, f: rich_line(d, W / 2, 800 + (1 - k) * 30, fit_segs(wordmark(116), CW)))
    a = ease(prog(t, .5, .4))
    def txt(d, f):
        d.text((W / 2, 915), line1, font=F('pb', 50), fill=WHITE, anchor='mm')
        d.text((W / 2, 995), line2, font=F('is', 34), fill=CYAN, anchor='mm')
    faded(fr, a, txt)
    cc = back(prog(t, .9, .45))
    if cc > 0:
        def cta_fn(d, f):
            bw, bh = max(560, F('pb', 42).getlength(cta) + 120) * cc, 112 * cc
            g, m = grad_rect((bw, bh), CYAN, VIOLET, radius=int(bh / 2))
            f.paste(g, (int(W / 2 - bw / 2), int(1160 - bh / 2)), m)
            if cc > .7: d.text((W / 2, 1160), cta, font=F('pb', 42), fill=WHITE, anchor='mm')
        faded(fr, clamp(cc), cta_fn)
    return fr

# ---------- voice (Kokoro TTS) ----------
TTS_DIR = os.environ.get('SHORTGEN_TTS_DIR', os.path.join(os.path.expanduser('~'), '.cache', 'shortgen'))
_KOKORO_URLS = {
    'kokoro.onnx': 'https://github.com/thewh1teagle/kokoro-onnx/releases/download/model-files-v1.0/kokoro-v1.0.int8.onnx',
    'voices.bin': 'https://github.com/thewh1teagle/kokoro-onnx/releases/download/model-files-v1.0/voices-v1.0.bin',
}

def setup_tts():
    """Download the Kokoro model (~90 MB + voices) once into TTS_DIR."""
    os.makedirs(TTS_DIR, exist_ok=True)
    for fn, url in _KOKORO_URLS.items():
        p = os.path.join(TTS_DIR, fn)
        if not os.path.exists(p) or os.path.getsize(p) < 1_000_000:
            print(f'Downloading {fn} ...'); urllib.request.urlretrieve(url, p + '.part'); os.replace(p + '.part', p)

def make_voice(lines, out_dir, voice=None, speed=None, lead=.45, gap=.30, tail=.7, last_tail=1.6, hook=False):
    """lines: [(scene_idx, spoken_text, subtitle_text)]. Spell tricky words phonetically in spoken_text
    (e.g. 'C S S', 'L C P', 'fetch priority', 'seven point one'). Writes voice.wav + timeline.json.
    hook=True: scene 0 is a hook card, so its voice starts almost instantly (0.08 s) with a short tail."""
    voice = voice or BRAND['voice']; speed = speed or BRAND['speed']
    setup_tts()
    import soundfile as sf
    from kokoro_onnx import Kokoro
    k = Kokoro(os.path.join(TTS_DIR, 'kokoro.onnx'), os.path.join(TTS_DIR, 'voices.bin'))
    SR = 24000; scenes = {}
    for sc, spoken, sub in lines:
        a, sr = k.create(spoken, voice=voice, speed=speed, lang='en-us')
        idx = np.where(np.abs(a) > 0.01)[0]
        a = a[max(idx[0] - 600, 0): idx[-1] + 1200]
        scenes.setdefault(sc, []).append((sub, a))
    tl, full = [], []
    last = max(scenes)
    for sc in range(last + 1):
        ld = .08 if (hook and sc == 0) else lead
        parts = [np.zeros(int(ld * SR))]; t = ld; cues = []
        for sub, a in scenes.get(sc, []):
            d = len(a) / SR
            cues.append({'start': round(t, 3), 'end': round(t + d, 3), 'text': sub})
            parts += [a, np.zeros(int(gap * SR))]; t += d + gap
        tl_ = last_tail if sc == last else (.45 if (hook and sc == 0) else tail)
        if not scenes.get(sc): t = 3.0          # silent scene default
        else: t += tl_ - gap
        dur = round(math.ceil(t * FPS) / FPS, 4)
        a = np.concatenate(parts); n = int(round(dur * SR))
        a = np.pad(a, (0, max(0, n - len(a))))[:n]
        full.append(a); tl.append({'scene': sc, 'dur': dur, 'cues': cues})
    os.makedirs(out_dir, exist_ok=True)
    sf.write(os.path.join(out_dir, 'voice.wav'), np.concatenate(full), SR)
    json.dump(tl, open(os.path.join(out_dir, 'timeline.json'), 'w'), indent=1)
    return tl

def add_end_scene_voice(lines, end_idx, text=None, subtitle=None):
    """Append the end-card line (defaults to brand.json 'end_voice')."""
    text = text or BRAND['end_voice']
    return lines + [(end_idx, text, subtitle or text)]

# ---------- music ----------
def make_music(D, path, seed=0):
    rng = np.random.default_rng(seed)
    sr = 44100; n = int(sr * D)
    hz = lambda m: 440 * 2 ** ((m - 69) / 12)
    chords = [[57, 60, 64, 69], [53, 57, 60, 65], [48, 55, 60, 64], [55, 59, 62, 67]]
    out = np.zeros(n); cl = 2.4
    for i in range(int(D / cl) + 1):
        s = int(i * cl * sr); e = min(n, int((i + 1) * cl * sr) + int(.4 * sr))
        if s >= n: break
        tt = np.arange(e - s) / sr
        env = np.minimum(1, tt / .3) * np.exp(-tt * .4) * np.clip((cl + .4 - tt) / .4, 0, 1)
        for m in chords[i % 4]:
            out[s:e] += env * (np.sin(2 * np.pi * hz(m) * tt) + .25 * np.sin(4 * np.pi * hz(m) * tt)) * .07
        out[s:e] += env * np.sin(2 * np.pi * hz(chords[i % 4][0] - 12) * tt) * .18
    bt = .6; k = 0
    while k * bt < D - .3:
        s = int(k * bt * sr); L = min(int(.25 * sr), n - s); tt = np.arange(L) / sr
        if k % 2 == 0: out[s:s + L] += np.sin(2 * np.pi * (55 + 90 * np.exp(-tt * 30)) * tt) * np.exp(-tt * 14) * .35
        else: out[s:s + L] += rng.standard_normal(L) * np.exp(-tt * 60) * .05
        s2 = s + int(bt / 2 * sr); L2 = min(int(.05 * sr), n - s2)
        if L2 > 0: out[s2:s2 + L2] += rng.standard_normal(L2) * np.exp(-np.arange(L2) / sr * 120) * .03
        k += 1
    fade = np.ones(n); fi, fo = int(.5 * sr), int(2 * sr)
    fade[:fi] = np.linspace(0, 1, fi); fade[-fo:] = np.linspace(1, 0, fo)
    out *= fade; out /= np.abs(out).max() / .7
    st = (np.stack([out, out], 1) * 32767).astype('<i2')
    w = wave.open(path, 'wb'); w.setnchannels(2); w.setsampwidth(2); w.setframerate(sr); w.writeframes(st.tobytes()); w.close()

# ---------- render ----------
FADE = .25
_FNS = None; _TL = None; _OUT = None

def render_frame(i, t, guide=False):
    sc = _TL[i]; D = sc['dur']
    fr = _FNS[i](t, D, sc['cues'])
    a = 1.0
    if i > 0: a = min(a, ease(t / FADE))
    if i < len(_FNS) - 1: a = min(a, ease((D - t) / FADE))
    if a < 1: fr = Image.blend(BG, fr, clamp(a))
    if guide: ImageDraw.Draw(fr).rectangle((SAFE_X0, 0, SAFE_X1, SAFE_Y1), outline=(255, 0, 0), width=2)
    return fr

def _render_scene(i):
    check_ffmpeg()
    D = _TL[i]['dur']; n = int(round(D * FPS))
    tmp = os.path.join(_OUT, f'scene{i+1}.tmp.mp4'); fin = os.path.join(_OUT, f'scene{i+1}.mp4')
    cmd = ['ffmpeg', '-y', '-loglevel', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-',
           '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '18', '-pix_fmt', 'yuv420p', '-r', str(FPS), tmp]
    pr = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    for f in range(n): pr.stdin.write(render_frame(i, f / FPS).tobytes())
    pr.stdin.close()
    if pr.wait() != 0: raise RuntimeError(f'ffmpeg failed on scene {i+1}')
    os.replace(tmp, fin); return fin

def bind(fns, timeline, out_dir):
    global _FNS, _TL, _OUT
    assert len(fns) == len(timeline), f'{len(fns)} scene functions but {len(timeline)} timeline scenes'
    _FNS, _TL, _OUT = fns, timeline, out_dir

def contact_sheet(fns, timeline, out_dir, picks=None, hook=False):
    """Render key stills (with safe-zone guide) into one sheet.png to LOOK AT before the full render.
    picks: [(scene_idx, t), ...]; default = 75% through each scene (with hook=True the first still is the hook at t=0)."""
    bind(fns, timeline, out_dir)
    if not picks:
        picks = [(i, s['dur'] * .75) for i, s in enumerate(timeline)]
        if hook: picks[0] = (0, 0.0)
    ims = [render_frame(i, t, guide=True).resize((432, 768)) for i, t in picks]
    sh = Image.new('RGB', (432 * len(ims), 768))
    for k, im in enumerate(ims): sh.paste(im, (k * 432, 0))
    p = os.path.join(out_dir, 'sheet.png'); sh.save(p); return p

def render_all(fns, timeline, out_dir, workers=2):
    """Render every scene to sceneN.mp4 (parallel on Linux/macOS, sequential on Windows)."""
    bind(fns, timeline, out_dir)
    import multiprocessing as mp
    if workers > 1 and 'fork' in mp.get_all_start_methods():
        with mp.get_context('fork').Pool(workers) as p:
            return p.map(_render_scene, range(len(fns)))
    return [_render_scene(i) for i in range(len(fns))]

def check_ffmpeg():
    if not shutil.which('ffmpeg'):
        sys.exit('ffmpeg not found. Install it: winget install Gyan.FFmpeg | brew install ffmpeg | sudo apt install ffmpeg')

def finalize(out_dir, name, small_copy=True):
    """Concat scenes, mix voice + music. Returns (full_mp4, small_mp4). small_mp4 is a
    <3.8 MB copy for upload tools with size limits (same file when already small)."""
    tl = json.load(open(os.path.join(out_dir, 'timeline.json')))
    D = sum(s['dur'] for s in tl)
    make_music(D, os.path.join(out_dir, 'music.wav'))
    with open(os.path.join(out_dir, 'list.txt'), 'w') as f:
        for i in range(len(tl)): f.write(f"file 'scene{i+1}.mp4'\n")
    run = lambda *a: subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', *a], check=True, cwd=out_dir)
    run('-f', 'concat', '-safe', '0', '-i', 'list.txt', '-c', 'copy', 'silent.mp4')
    full = f'{name}.mp4'
    run('-i', 'silent.mp4', '-i', 'voice.wav', '-i', 'music.wav', '-filter_complex',
        '[1:a]aresample=44100,aformat=channel_layouts=stereo,volume=1.6,highpass=f=70[v];[2:a]volume=0.16[m];'
        '[v][m]amix=inputs=2:duration=longest:normalize=0,alimiter=limit=0.95[a]',
        '-map', '0:v', '-map', '[a]', '-c:v', 'copy', '-c:a', 'aac', '-b:a', '192k', '-shortest', '-movflags', '+faststart', 'o.tmp.mp4')
    os.replace(os.path.join(out_dir, 'o.tmp.mp4'), os.path.join(out_dir, full))
    up = f'{name}_small.mp4'
    if not small_copy: return os.path.join(out_dir, full), os.path.join(out_dir, full)
    if os.path.getsize(os.path.join(out_dir, full)) < 3_600_000:
        import shutil; shutil.copy(os.path.join(out_dir, full), os.path.join(out_dir, up))
        return os.path.join(out_dir, full), os.path.join(out_dir, up)
    vbr = max(200, int((3.0 * 8 * 1024) / D) - 64)
    run('-i', full, '-c:v', 'libx264', '-preset', 'slow', '-b:v', f'{vbr}k', '-pass', '1', '-an', '-f', 'null', os.devnull)
    run('-i', full, '-c:v', 'libx264', '-preset', 'slow', '-b:v', f'{vbr}k', '-pass', '2', '-pix_fmt', 'yuv420p',
        '-c:a', 'aac', '-b:a', '64k', '-movflags', '+faststart', 'u.tmp.mp4')
    os.replace(os.path.join(out_dir, 'u.tmp.mp4'), os.path.join(out_dir, up))
    return os.path.join(out_dir, full), os.path.join(out_dir, up)


def run(fns, lines, out_dir, name, argv=None, hook=False):
    """One-call pipeline used by the examples:
        python my_video.py          -> voice + full render + final MP4
        python my_video.py sheet    -> voice + contact sheet only (check layout first)
    hook=True when scene 0 is Z.hook_scene (voice starts instantly on the hook)."""
    argv = sys.argv[1:] if argv is None else argv
    os.makedirs(out_dir, exist_ok=True)
    tl = make_voice(lines, out_dir, hook=hook)
    if argv[:1] == ['sheet']:
        p = contact_sheet(fns, tl, out_dir, hook=hook); print(p); return p
    render_all(fns, tl, out_dir)
    full, small = finalize(out_dir, name)
    print(full); return full
