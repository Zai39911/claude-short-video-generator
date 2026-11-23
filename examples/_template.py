"""Template: copy this file, rename it, and write your own scenes.

    python examples/my_topic.py sheet   # renders out/my_topic/sheet.png - LOOK at it first
    python examples/my_topic.py         # full render -> out/my_topic/<NAME>.mp4

Rules of thumb
- 4-5 scenes + Z.end_scene: hook (the mistake) -> fix (code) -> demo/why -> extra tip -> end card.
- Keep everything inside x 108-972 and above y Z.SUB_TOP (1270). Nothing below y 1536.
- Spell tricky words for the voice in the *spoken* text ("C S S", "P H P", "seven point one"),
  keep normal spelling in the *subtitle* text.
- Time animations from cue times: c[i]['start'] is when sentence i of this scene starts.
"""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from shortgen import engine as Z
from shortgen.engine import F, ease, back, prog, clamp, faded, chip, cross

OUT = os.path.join('out', 'my_topic')
NAME = 'My_Topic'

LINES = [
    (0, "Still doing it the old way?", "Still doing it the old way?"),
    (1, "Here's the one line fix.", "Here's the one-line fix."),
]
LINES = Z.add_end_scene_voice(LINES, 2)

S = Z.SYN
CODE = [
    [('.box', S['tag']), (' {', S['txt'])],
    [('  aspect-ratio', S['attr']), (': ', S['txt']), ('16 / 9', S['num']), (';', S['txt'])],
    [('}', S['txt'])],
]

def s1(t, D, c):
    fr = Z.new_frame()
    Z.caption(fr, t, [('The ', Z.WHITE, F('pb', 66)), ('problem', Z.RED, F('pb', 66))])
    a = back(prog(t, .4, .5))
    if a > 0:
        faded(fr, clamp(a), lambda d, f: (d.ellipse((Z.W/2-90, 650, Z.W/2+90, 830), fill=Z.RED), cross(d, Z.W/2, 740, 80, Z.WHITE, 14)))
    Z.cue_subs(fr, t, c); return fr

def s2(t, D, c):
    fr = Z.new_frame()
    Z.caption(fr, t, [('The ', Z.WHITE, F('pb', 66)), ('fix', Z.GREEN, F('pb', 66))])
    k = ease(prog(t, .15, .45)); font = F('mono', 40)
    def fn(d, f):
        pos, h = Z.code_card(d, Z.SAFE_X0, 400 + (1 - k) * 40, Z.CW, CODE, int(clamp((t - .4) / 1.5) * Z.code_len(CODE)), font, 60, 'style.css')
        Z.highlight_token(d, pos, font, '  aspect-ratio', ';', Z.GREEN, ease(prog(t, 2.0, .4)), lh=60)
    faded(fr, k, fn)
    Z.cue_subs(fr, t, c); return fr

def s3(t, D, c):
    return Z.end_scene(t, D, c)

FNS = [s1, s2, s3]

if __name__ == '__main__':
    Z.run(FNS, LINES, OUT, NAME)
