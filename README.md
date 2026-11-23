# 🎬 Claude YouTube Shorts Generator

**Turn any coding tip into an animated YouTube Short, TikTok or Reel with AI voiceover, word-by-word captions and background music. Write it in Python, or let Claude write it for you.**

<p align="center">
  <img src="assets/demo/demo.gif" alt="Demo: a CSS clamp() Short generated with this tool" width="300">
</p>

<p align="center">
  <a href="#-quick-start">Quick start</a> ·
  <a href="#-use-it-with-claude">Use with Claude</a> ·
  <a href="docs/API.md">API</a> ·
  <a href="examples/">Examples</a> ·
  <a href="assets/demo/demo.mp4">Full demo video</a>
</p>

![Python](https://img.shields.io/badge/python-3.10%2B-blue) ![License: MIT](https://img.shields.io/badge/license-MIT-green) ![Output](https://img.shields.io/badge/output-1080x1920%20MP4-purple) ![Cost](https://img.shields.io/badge/API%20cost-%240-brightgreen)

> Created by **[ZaiTech](https://www.youtube.com/channel/UCI0puNx7zbNASkA3In5bjlw)**, a web development studio.
> **Unofficial community project.** Built for and with [Claude](https://claude.ai). Not affiliated with or endorsed by Anthropic.

---

## ✨ What it makes

![Frames from the demo Short](assets/demo/frames.png)

- **Vertical 1080×1920, 30 fps MP4**, ready for YouTube Shorts, TikTok and Instagram Reels.
- **Animated code cards** with syntax colours, typing effect and token highlights, plus browser mockups, chips, checkmarks and progress bars.
- **AI voiceover** with [Kokoro TTS](https://github.com/thewh1teagle/kokoro-onnx). It runs locally and is free, with no API key.
- **Word-by-word subtitles**, synced to the voice.
- **Background music**, generated in code, so it's royalty-free.
- **Mobile safe zone built in**: nothing in the bottom 20% or near the edges, so the platform UI never covers your content.
- **Your brand**: name, logo letter, colours and end card come from one `brand.json`.
- **$0 to run**: everything runs on your machine.

## 🚀 Quick start

**1. Install** (Python 3.10+ and ffmpeg)

```bash
git clone https://github.com/Zai39911/claude-youtube-shorts-generator.git
cd claude-youtube-shorts-generator
pip install -r requirements.txt
```

Install ffmpeg if you don't have it:

| OS | Command |
|---|---|
| Windows | `winget install Gyan.FFmpeg` |
| macOS | `brew install ffmpeg` |
| Ubuntu/Debian | `sudo apt install ffmpeg` |

**2. Render the example**

```bash
python examples/css_clamp.py sheet   # preview: out/css_clamp/sheet.png
python examples/css_clamp.py         # full video: out/css_clamp/CSS_clamp_Responsive_Font_Size.mp4
```

The first run downloads the Kokoro voice model (~90 MB) to `~/.cache/shortgen`.

**3. Brand it**

```bash
cp brand.example.json brand.json     # then edit name, colours, end card text
```

**4. Make your own video**

```bash
cp examples/_template.py examples/my_topic.py
python examples/my_topic.py sheet
python examples/my_topic.py
```

## 🧠 How a video is written

A video is one small Python file with two parts.

**The script.** Each line is `(scene, spoken text, subtitle text)`:

```python
LINES = [
    (0, "Still writing five media queries just to resize one heading?",
        "Still writing 5 media queries just to resize one heading?"),
    (1, "Use C S S clamp. It takes three values.",          # spelled out for the voice
        "Use CSS clamp(). It takes 3 values."),             # normal spelling on screen
]
LINES = Z.add_end_scene_voice(LINES, 2)
```

**The scenes.** Each scene is a function that draws one frame at time `t`:

```python
def s2(t, D, c):                       # t = seconds into scene, c = sentence cue times
    fr = Z.new_frame()                 # background + brand header
    Z.caption(fr, t, [('The fix: ', Z.WHITE, F('pb', 66)), ('clamp()', Z.CYAN, F('mono', 66))])
    def draw(d, f):
        Z.code_card(d, Z.SAFE_X0, 390, Z.CW, CODE, typed=int(t * 20), font=F('mono', 38), lh=64)
    faded(fr, ease(prog(t, .15, .45)), draw)
    Z.cue_subs(fr, t, c)               # synced subtitles
    return fr

FNS = [s1, s2, s3, Z.end_scene]
Z.run(FNS, LINES, OUT, NAME)
```

Scene lengths come from the voiceover, so visuals and narration always match. See **[docs/API.md](docs/API.md)** for every helper.

**Recommended structure (35–60 s):** hook (the mistake) → fix (code) → demo/why → extra tip → end card.

## 🤖 Use it with Claude

This repo includes a **[`SKILL.md`](SKILL.md)** so Claude can write and render videos for you:

1. Add the skill to Claude. Upload `SKILL.md` as a custom skill, or put the repo where Claude Code can read it.
2. Ask, for example: *"Make a Short about the CSS `:has()` selector"* or *"Make a 40-second video on PHP `str_contains()` vs `strpos()`"*.
3. Claude checks the facts, writes the script and scenes, previews the contact sheet, fixes the layout and renders the MP4.

It works well for daily content: pair it with a scheduled task in Claude to get one new Short a day.

## 🎨 `brand.json`

```json
{
  "name_left": "Dev", "name_right": "Shorts", "logo_letter": "D",
  "primary": "#22D3EE", "secondary": "#8B5CF6",
  "end_line1": "Follow for daily coding tips",
  "end_line2": "CSS  •  HTML  •  PHP  •  JavaScript",
  "end_cta": "Subscribe",
  "end_voice": "Follow for more daily coding tips.",
  "voice": "af_heart", "speed": 1.0
}
```

`voice` is any Kokoro voice, for example `af_heart`, `af_bella`, `am_michael` or `bf_emma`.

## 📁 Project structure

```
shortgen/engine.py      the engine: drawing helpers, TTS, subtitles, music, rendering
examples/css_clamp.py   full example (the demo video)
examples/_template.py   starting point for your own videos
brand.example.json      branding config
SKILL.md                Claude skill instructions
docs/API.md             helper reference
assets/fonts/           bundled open-licence fonts (Poppins, Inter, DejaVu Sans Mono)
```

## ❓ FAQ

**Does it upload to YouTube or TikTok?** No. It makes the MP4, and you upload it yourself (or with your own automation). That keeps the project free of API keys and platform-policy risk.

**Do I need a GPU?** No. Kokoro runs on CPU, and a 40-second Short renders in about 1–2 minutes.

**Windows?** Yes. Rendering runs scene by scene on Windows and in parallel on Linux and macOS.

**Do I need to disclose AI on YouTube?** YouTube asks creators to disclose *realistic* altered or synthetic content. Animated explainers with a generic narrator usually don't need it, but read [YouTube's policy](https://support.google.com/youtube/answer/14328491) and decide for your own videos.

## 🤝 Contributing

Pull requests are welcome: new scene helpers, example topics, voices or bug fixes. See [CONTRIBUTING.md](CONTRIBUTING.md).

## 👋 Built by ZaiTech

Created and maintained by **ZaiTech** ([@Zai39911](https://github.com/Zai39911)): web development, WordPress, WooCommerce, Shopify, PHP and Laravel.

- 📺 Coding Shorts made with this tool: [ZaiTech on YouTube](https://www.youtube.com/channel/UCI0puNx7zbNASkA3In5bjlw)
- 💬 Questions or ideas: [open an issue](https://github.com/Zai39911/claude-youtube-shorts-generator/issues)

## 📜 License and credits

- Code: [MIT](LICENSE)
- Voice: [kokoro-onnx](https://github.com/thewh1teagle/kokoro-onnx) (MIT) running the [Kokoro-82M](https://huggingface.co/hexgrad/Kokoro-82M) model (Apache-2.0)
- Fonts: [Poppins](https://github.com/itfoundry/Poppins) and [Inter](https://github.com/rsms/inter) (SIL Open Font License 1.1), [DejaVu](https://dejavu-fonts.github.io/) (Bitstream Vera licence). Licences are in `assets/fonts/`.
- "Claude" is a trademark of Anthropic. This project is independent and unofficial.

Please use it responsibly: make accurate, original content and follow each platform's terms and community guidelines.

---

⭐ **If this saves you time, star the repo.** It helps other creators find it.
