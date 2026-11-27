"""Hook-first daily Short (~30 s): stop pasting script tags into header.php, use wp_enqueue_script().

    python examples/hook_wp_enqueue.py sheet   # first still = the hook at t=0 (your thumbnail)
    python examples/hook_wp_enqueue.py         # full render -> out/hook_wp_enqueue/*.mp4

Format: scene 0 = Z.hook_scene (fully visible at frame 0, no fade-in) -> problem -> fix -> bonus -> end card.
The last spoken line loops back into the hook so viewers rewatch.
"""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from shortgen import engine as Z
from shortgen.engine import F, ease, back, prog, clamp, mix, faded, chip, cross

OUT = os.path.join('out', 'hook_wp_enqueue')
NAME = 'WordPress_Scripts_in_header_php'

# (scene, spoken, subtitle). Scene 0 = hook: ONE short sentence (< ~2.5 s) matching the on-screen words.
LINES = [
    (0, "Never paste scripts into header dot P H P.", "Never paste scripts into header.php."),
    (1, "They block your page, and plugins can load the same file twice.",
        "They block your page, and plugins can load the same file twice."),
    (2, "Use W P enqueue script in functions dot P H P, with a handle, dependencies and a version.",
        "Use wp_enqueue_script() in functions.php, with a handle, dependencies and a version."),
    (3, "On WordPress six point three or newer, add the defer strategy so it never blocks the page.",
        "On WordPress 6.3+, add the 'defer' strategy so it never blocks the page."),
    # last line loops back into the hook
    (4, "Follow for more. And stop pasting scripts into header dot P H P.",
        "Follow for more. And stop pasting scripts into header.php."),
]

T, A, S, OK, CM, TX, NUM, KW = (Z.SYN[k] for k in ('tag', 'attr', 'str', 'ok', 'com', 'txt', 'num', 'kw'))

OLD = [
    [('<!-- header.php -->', CM)],
    [('<head>', T)],
    [('  <', T), ('script', T), (' src', A), ('=', TX), ('"/js/slider.js"', S), ('>', T)],
    [('  </script>', T)],
    [('  <?php wp_head(); ?>', KW)],
    [('</head>', T)],
]
NEW = [
    [('add_action', A), ("(", TX), ("'wp_enqueue_scripts'", S), (',', TX)],
    [('  function () {', KW)],
    [('  wp_enqueue_script', OK), ('(', TX)],
    [("    'zt-slider'", S), (',', TX)],
    [("    get_theme_file_uri", A), ("(", TX)],
    [("      'js/slider.js'", S), ('),', TX)],
    [("    ['jquery']", Z.ORANGE), (',', TX)],
    [("    '1.0'", Z.YELLOW), (',', TX)],
    [('  );', TX)],
    [('});', TX)],
]
DEFER = [
    [('wp_enqueue_script', OK), ('(', TX)],
    [("  'zt-slider', $src,", S)],
    [("  ['jquery'], '1.0',", TX)],
    [('  [ ', TX), ("'strategy'", A), (' => ', TX), ("'defer'", Z.GREEN), (' ]', TX)],
    [(');', TX)],
]

def s0(t, D, c):   # HOOK: visible from frame 0, no fade-in
    return Z.hook_scene(t, D, c, tag="DON'T DO THIS", icon='cross', accent=Z.RED, lines=[
        [('Never paste', Z.WHITE)],
        [('scripts', Z.YELLOW), (' into', Z.WHITE)],
        [('header.php', Z.RED)],
    ], sub='One file fixes it')

def s1(t, D, c):
    fr = Z.new_frame()
    Z.caption(fr, t, [('This breaks ', Z.WHITE, F('pb', 66)), ('your site', Z.RED, F('pb', 66))])
    k = ease(prog(t, .1, .4)); font = F('mono', 34)
    def fn(d, f):
        pos, h = Z.code_card(d, Z.SAFE_X0, 400 + (1 - k) * 40, Z.CW, OLD,
                             int(clamp((t - .2) / 1.4) * Z.code_len(OLD)), font, 58, 'header.php')
        Z.highlight_token(d, pos, font, '  <', '"/js/slider.js"', Z.RED, ease(prog(t, 1.4, .4)), lh=58)
        for i, it in enumerate(['Blocks the page', 'Can load twice']):
            a = ease(prog(t, c[0]['start'] + .4 + i * 1.3, .35))
            if a > 0:
                yy = 400 + h + 100 + i * 84
                d.ellipse((Z.SAFE_X0 + 40, yy - 28, Z.SAFE_X0 + 96, yy + 28), fill=Z.RED)
                cross(d, Z.SAFE_X0 + 68, yy, 24, Z.WHITE, 6)
                d.text((Z.SAFE_X0 + 124, yy), it, font=F('pb', 44), fill=mix(Z.BG1, Z.WHITE, a), anchor='lm')
    faded(fr, k, fn)
    Z.cue_subs(fr, t, c); return fr

def s2(t, D, c):
    fr = Z.new_frame()
    Z.caption(fr, t, [('Fix: ', Z.WHITE, F('pb', 56)), ('wp_enqueue_script()', Z.CYAN, F('mono', 50))])
    k = ease(prog(t, .1, .4)); font = F('mono', 34)
    def fn(d, f):
        pos, h = Z.code_card(d, Z.SAFE_X0, 380 + (1 - k) * 40, Z.CW, NEW,
                             int(clamp((t - .3) / 2.4) * Z.code_len(NEW)), font, 56, 'functions.php')
        for tok, lab, col, dt in [("    'zt-slider'", 'HANDLE', Z.CYAN, 2.4), ("    ['jquery']", 'DEPS', Z.PINK, 3.0),
                                  ("    '1.0'", 'VERSION', Z.YELLOW, 3.6)]:
            a = back(prog(t, c[0]['start'] + dt, .4)); p = [q for q in pos if q[0] == tok]
            if a > 0 and p:
                faded(f, clamp(a), lambda dd, ff, y=p[0][2], lab=lab, col=col:
                      chip(dd, Z.SAFE_X1 - 110, y - 12, lab, F('ib', 24), Z.INK, col, padx=14, pady=7))
    faded(fr, k, fn)
    Z.cue_subs(fr, t, c); return fr

def s3(t, D, c):
    fr = Z.new_frame()
    Z.caption(fr, t, [('Bonus: ', Z.WHITE, F('pb', 66)), ("'defer'", Z.GREEN, F('mono', 62))])
    k = ease(prog(t, .1, .4)); font = F('mono', 34)
    def fn(d, f):
        pos, h = Z.code_card(d, Z.SAFE_X0, 400 + (1 - k) * 40, Z.CW, DEFER,
                             int(clamp((t - .2) / 1.6) * Z.code_len(DEFER)), font, 58, 'functions.php')
        Z.highlight_token(d, pos, font, "'strategy'", "'defer'", Z.GREEN, ease(prog(t, c[0]['start'] + 1.6, .5)), lh=58)
        b = back(prog(t, c[0]['start'] + .3, .5))
        if b > 0:
            faded(f, clamp(b), lambda dd, ff: chip(dd, Z.W / 2, 400 + h + 110, 'WordPress 6.3+', F('pb', 40), Z.INK, Z.CYAN, padx=36, pady=16))
    faded(fr, k, fn)
    Z.cue_subs(fr, t, c); return fr

def s4(t, D, c):
    fr = Z.end_scene(t, D, c)
    Z.cue_subs(fr, t, c); return fr

FNS = [s0, s1, s2, s3, s4]

if __name__ == '__main__':
    Z.run(FNS, LINES, OUT, NAME, hook=True)
