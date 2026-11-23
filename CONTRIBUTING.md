# Contributing

Thanks for helping! Small, focused pull requests are easiest to review.

## Good first contributions
- A new example in `examples/` (a real coding tip, 35–60 s, facts checked against official docs).
- New scene helpers in `shortgen/engine.py` (e.g. terminal window, diff view, bar chart).
- Docs fixes and translations.

## Rules
- Keep everything inside the safe zone (x 108–972, nothing below y 1536).
- Don't commit rendered videos (`out/` is ignored) or downloaded model files.
- Only add assets you have the right to share (open-licence fonts, your own images).
- Run `python examples/css_clamp.py sheet` and `python examples/_template.py sheet` before opening a PR.

## Reporting bugs
Open an issue with your OS, Python version, `ffmpeg -version`, the command you ran and the full error.
