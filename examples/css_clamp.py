"""Example Short: CSS clamp() for responsive font sizes.

    python examples/css_clamp.py sheet   # check layout (out/css_clamp/sheet.png)
    python examples/css_clamp.py         # render the final MP4
"""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from shortgen import engine as Z
from shortgen.engine import F, ease, ease_io, back, prog, clamp, mix, faded, chip, rich_line, check, cross
from PIL import ImageDraw

OUT = os.path.join('out', 'css_clamp')
NAME = 'CSS_clamp_Responsive_Font_Size'

LINES = [
    (0, "Still writing five media queries just to resize one heading?", "Still writing 5 media queries just to resize one heading?"),
    (0, "There's a one line fix.", "There's a one-line fix."),
    (1, "Use C S S clamp. It takes three values: a minimum, a preferred size, and a maximum.",
        "Use CSS clamp(). It takes 3 values: a minimum, a preferred size and a maximum."),
    (1, "The browser uses the preferred size, but never goes below the minimum or above the maximum.",
        "The browser uses the preferred size, but never goes below the minimum or above the maximum."),
    (2, "Now your heading scales smoothly from phone to desktop, with zero media queries.",
        "Now your heading scales smoothly from phone to desktop, with zero media queries."),
    (3, "You can use clamp for padding, margins and widths too, and it works in all modern browsers.",
        "Use clamp() for padding, margins and widths too. It works in all modern browsers."),
]
LINES = Z.add_end_scene_voice(LINES, 4)

T, A, S, OK, CM, TX, NUM = Z.SYN['tag'], Z.SYN['attr'], Z.SYN['str'], Z.SYN['ok'], Z.SYN['com'], Z.SYN['txt'], Z.SYN['num']
OLD = [
    [('h1', T), (' { ', TX), ('font-size', A), (': ', TX), ('2rem', NUM), ('; }', TX)],
    [('@media', Z.VIOLET), (' (min-width:', TX), ('600px', NUM), (')', TX)],
    [('  h1', T), (' { ', TX), ('font-size', A), (': ', TX), ('2.5rem', NUM), ('; }', TX)],
    [('@media', Z.VIOLET), (' (min-width:', TX), ('900px', NUM), (')', TX)],
    [('  h1', T), (' { ', TX), ('font-size', A), (': ', TX), ('3rem', NUM), ('; }', TX)],
    [('/* ...and more */', CM)],
]
NEW = [
    [('h1', T), (' {', TX)],
    [('  font-size', A), (': ', TX)],
    [('    clamp(', OK), ('2rem', NUM), (', ', TX), ('5vw + 1rem', S), (', ', TX), ('4rem', NUM), (');', OK)],
    [('}', TX)],
]

def s1(t, D, c):
    fr = Z.new_frame()
    Z.caption(fr, t, [('Too many ', Z.WHITE, F('pb', 66)), ('media queries', Z.RED, F('pb', 66)), ('?', Z.WHITE, F('pb', 66))])
    k = ease(prog(t, .2, .5)); font = F('mono', 36)
    def fn(d, f):
        pos, h = Z.code_card(d, Z.SAFE_X0, 400 + (1 - k) * 40, Z.CW, OLD, int(clamp((t - .4) / 2.2) * Z.code_len(OLD)), font, 60, 'style.css')
        x = ease(prog(t, c[1]['start'], .4))
        if x > 0:
            y = 400 + h + 120
            d.ellipse((Z.W / 2 - 70 * x, y - 70 * x, Z.W / 2 + 70 * x, y + 70 * x), fill=Z.RED)
            if x > .6: cross(d, Z.W / 2, y, 60, Z.WHITE, 12)
            d.text((Z.W / 2, y + 120), '6+ lines for ONE heading', font=F('pb', 44), fill=Z.RED, anchor='mm')
    faded(fr, k, fn)
    Z.cue_subs(fr, t, c); return fr

def s2(t, D, c):
    fr = Z.new_frame()
    Z.caption(fr, t, [('The fix: ', Z.WHITE, F('pb', 66)), ('clamp()', Z.CYAN, F('mono', 66))])
    k = ease(prog(t, .15, .45)); font = F('mono', 38)
    def fn(d, f):
        pos, h = Z.code_card(d, Z.SAFE_X0, 390 + (1 - k) * 40, Z.CW, NEW, int(clamp((t - .5) / 2.0) * Z.code_len(NEW)), font, 64, 'style.css')
        labels = [('2rem', 'MIN', Z.YELLOW, .3), ('5vw + 1rem', 'PREFERRED', Z.ORANGE, .9), ('4rem', 'MAX', Z.YELLOW, 1.5)]
        for tok, lab, col, dt in labels:
            a = back(prog(t, c[0]['end'] - .9 + dt, .4))
            p = [q for q in pos if q[0] == tok]
            if a > 0 and p:
                _, x, y = p[0]; cx = x + font.getlength(tok) / 2
                d.line((cx, y + 14, cx, y + 70), fill=col, width=4)
                chip(d, cx, y + 100, lab, F('ib', 26), Z.INK, col, padx=16, pady=8)
        g = ease(prog(t, c[1]['start'] + .3, .5))
        if g > 0:
            y0 = 390 + h + 190
            bx0, bx1 = Z.SAFE_X0 + 30, Z.SAFE_X1 - 30
            d.rounded_rectangle((bx0, y0, bx1, y0 + 26), radius=13, fill=Z.CARD2)
            span = (bx1 - bx0)
            d.rounded_rectangle((bx0 + span * .2, y0, bx0 + span * (.2 + .6 * g), y0 + 26), radius=13, fill=Z.ORANGE)
            d.line((bx0 + span * .2, y0 - 20, bx0 + span * .2, y0 + 46), fill=Z.YELLOW, width=5)
            d.line((bx0 + span * .8, y0 - 20, bx0 + span * .8, y0 + 46), fill=Z.YELLOW, width=5)
            d.text((bx0 + span * .2, y0 + 80), 'never smaller', font=F('is', 30), fill=Z.YELLOW, anchor='mm')
            d.text((bx0 + span * .8, y0 + 80), 'never bigger', font=F('is', 30), fill=Z.YELLOW, anchor='mm')
    faded(fr, k, fn)
    Z.cue_subs(fr, t, c); return fr

def s3(t, D, c):
    fr = Z.new_frame()
    Z.caption(fr, t, [('Scales ', Z.WHITE, F('pb', 66)), ('smoothly', Z.GREEN, F('pb', 66))])
    k = ease(prog(t, .15, .45))
    # animate viewport width 375 -> 1440 -> 375
    p = ease_io(prog(t, .8, 2.2)) - ease_io(prog(t, 3.6, 1.6))
    vw = 375 + (1440 - 375) * p
    size_px = min(max(32, vw * .05 + 16), 64)         # clamp(2rem, 5vw + 1rem, 4rem) at 16px root
    def fn(d, f):
        maxw = Z.CW; bw = 340 + (maxw - 340) * p
        x0 = Z.W / 2 - bw / 2; y0 = 420 + (1 - k) * 40
        ix0, iy0, ix1, iy1 = Z.browser(d, x0, y0, bw, 620, 'example.com')
        fs = int(size_px * 1.5)
        txt = 'Build faster.'
        font = F('pb', fs)
        while font.getlength(txt) > ix1 - ix0 - 30 and fs > 20: fs -= 2; font = F('pb', fs)
        d.text(((ix0 + ix1) / 2, iy0 + 200), txt, font=font, fill=Z.WHITE, anchor='mm')
        for i, ww in enumerate((.8, .6, .7)):
            yy = iy0 + 300 + i * 40
            d.rounded_rectangle(((ix0 + ix1) / 2 - (ix1 - ix0) * ww / 2, yy, (ix0 + ix1) / 2 + (ix1 - ix0) * ww / 2, yy + 18), radius=9, fill=Z.CARD2)
        dev = 'Phone' if vw < 700 else ('Tablet' if vw < 1100 else 'Desktop')
        chip(d, Z.W / 2, 1110, f'{dev}  ·  {int(vw)}px wide', F('is', 32), Z.WHITE, Z.CARD2, padx=28, pady=14)
        chip(d, Z.W / 2, 1200, f'font-size: {size_px:.0f}px', F('mono', 34), Z.INK, Z.GREEN, padx=28, pady=14)
    faded(fr, k, fn)
    Z.cue_subs(fr, t, c); return fr

def s4(t, D, c):
    fr = Z.new_frame()
    Z.caption(fr, t, [('Use it ', Z.WHITE, F('pb', 66)), ('everywhere', Z.CYAN, F('pb', 66))])
    rows = [('padding', 'clamp(1rem, 4vw, 3rem)'), ('margin', 'clamp(.5rem, 2vw, 2rem)'), ('width', 'clamp(300px, 80%, 900px)')]
    for i, (prop, val) in enumerate(rows):
        a = ease(prog(t, .4 + i * .5, .45))
        def fn(d, f, i=i, prop=prop, val=val, a=a):
            y0 = 420 + i * 190 + (1 - a) * 40
            Z.card(d, (Z.SAFE_X0, y0, Z.SAFE_X1, y0 + 160))
            d.text((Z.SAFE_X0 + 40, y0 + 62), prop, font=F('mono', 40), fill=Z.CYAN, anchor='ls')
            d.text((Z.SAFE_X0 + 40, y0 + 122), val, font=F('mono', 34), fill=Z.ORANGE, anchor='ls')
        faded(fr, a, fn)
    b = back(prog(t, c[0]['start'] + 3.0, .5))
    if b > 0:
        faded(fr, clamp(b), lambda d, f: chip(d, Z.W / 2, 1060, 'Works in all modern browsers', F('pb', 36), Z.INK, Z.GREEN, padx=34, pady=16))
    Z.cue_subs(fr, t, c); return fr

def s5(t, D, c):
    return Z.end_scene(t, D, c)          # texts come from brand.json

FNS = [s1, s2, s3, s4, s5]

if __name__ == '__main__':
    Z.run(FNS, LINES, OUT, NAME)
