# 🎬 Claude Short Video Generator

**Turn any coding tip into an animated short video for YouTube Shorts, TikTok, Instagram Reels and Facebook Reels, with AI voiceover, word-by-word captions and background music. Write it in Python, or let Claude write it for you.**

**🤖 Works inside Claude, no coding:** upload two ready-made skill ZIPs and ask for a video. [Install guide](docs/INSTALL-IN-CLAUDE.md)

**📅 New: auto-post daily.** With the included [daily-short-autopost skill](skills/daily-short-autopost/SKILL.md), Claude makes a new Short every day and **schedules it on YouTube Shorts, TikTok and your Facebook Page** automatically. [How to set it up ↓](#-use-it-with-claude-no-coding)

<p align="center">
  <img src="assets/demo/demo.gif" alt="Demo: a CSS clamp() Short generated with this tool" width="300">
</p>

<p align="center">
  <a href="#-quick-start">Quick start</a> ·
  <a href="#-beginner-setup-windows-step-by-step">Beginner setup</a> ·
  <a href="#-troubleshooting">Troubleshooting</a> ·
  <a href="#-use-it-with-claude-no-coding">Use with Claude</a> ·
  <a href="docs/API.md">API</a> ·
  <a href="examples/">Examples</a> ·
  <a href="assets/demo/demo.mp4">Full demo video</a>
</p>

[![CI](https://github.com/Zai39911/claude-short-video-generator/actions/workflows/ci.yml/badge.svg)](https://github.com/Zai39911/claude-short-video-generator/actions/workflows/ci.yml) ![Python](https://img.shields.io/badge/python-3.10%2B-blue) ![License: MIT](https://img.shields.io/badge/license-MIT-green) ![Output](https://img.shields.io/badge/output-1080x1920%20MP4-purple) ![Cost](https://img.shields.io/badge/API%20cost-%240-brightgreen)

> Created by **[ZaiTech](https://www.youtube.com/channel/UCI0puNx7zbNASkA3In5bjlw)**, a web development studio.
> **Unofficial community project.** Built for and with [Claude](https://claude.ai). Not affiliated with or endorsed by Anthropic.

---

## ✨ What it makes

![Frames from the demo Short](assets/demo/frames.png)

- **Vertical 1080×1920, 30 fps MP4**, ready for YouTube Shorts, TikTok, Instagram Reels and Facebook Reels: one video for every platform.
- **Animated code cards** with syntax colours, typing effect and token highlights, plus browser mockups, chips, checkmarks and progress bars.
- **AI voiceover** with [Kokoro TTS](https://github.com/thewh1teagle/kokoro-onnx). It runs locally and is free, with no API key.
- **Word-by-word subtitles**, synced to the voice.
- **Background music**, generated in code, so it's royalty-free.
- **Mobile safe zone built in**: nothing in the bottom 20% or near the edges, so the platform UI never covers your content.
- **Your brand**: name, logo letter, colours and end card come from one `brand.json`.
- **Daily auto-scheduling (optional)**: Claude picks a topic, makes the Short and schedules it on YouTube, TikTok and Facebook every day, with no API keys.
- **$0 to run**: everything runs on your machine.

## 🚀 Quick start

**1. Install** (Python 3.10+ and ffmpeg)

```bash
git clone https://github.com/Zai39911/claude-short-video-generator.git
cd claude-short-video-generator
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

## 🪟 Beginner setup (Windows, step by step)

New to Python? Follow these steps exactly.

1. **Install Python 3.10 or newer** from [python.org/downloads](https://www.python.org/downloads/). On the first installer screen, tick **"Add python.exe to PATH"**.
2. **Install ffmpeg and Git.** Open *PowerShell* and run:
   ```powershell
   winget install Gyan.FFmpeg
   winget install Git.Git
   ```
   Then close PowerShell and open it again so it picks up the new commands.
3. **Download the project and set it up:**
   ```powershell
   git clone https://github.com/Zai39911/claude-short-video-generator.git
   cd claude-short-video-generator
   py -m venv .venv
   .\.venv\Scripts\Activate.ps1
   pip install -r requirements.txt
   ```
   If PowerShell blocks `Activate.ps1`, run `Set-ExecutionPolicy -Scope CurrentUser RemoteSigned` once, then try again.
4. **Make the demo video:**
   ```powershell
   py examples\css_clamp.py
   ```
   The video is saved in `out\css_clamp\`. The first run takes a few extra minutes to download the voice model.

On **macOS or Linux**, use `python3 -m venv .venv` and `source .venv/bin/activate` instead.

## 🧰 Troubleshooting

| Problem | Fix |
|---|---|
| `ffmpeg not found` | Install ffmpeg (see above), then **open a new terminal**. Check with `ffmpeg -version`. |
| `python` is not recognised (Windows) | Use `py` instead of `python`, or reinstall Python with "Add to PATH" ticked. |
| `Activate.ps1 cannot be loaded` | Run `Set-ExecutionPolicy -Scope CurrentUser RemoteSigned` once. |
| Voice model download fails or stops | Delete the `~/.cache/shortgen` folder (`%USERPROFILE%\.cache\shortgen` on Windows) and run again. Behind a proxy? Download the two files listed in `shortgen/engine.py` (`_KOKORO_URLS`) into that folder by hand. |
| `pip install kokoro-onnx` fails | Upgrade pip (`python -m pip install -U pip`) and use 64-bit Python 3.10–3.12. |
| Text goes off the screen or overlaps | Run `... sheet` and look at `sheet.png`. The red box is the safe zone. Shorten code lines (≤30 chars at size 40) or use a smaller font. |
| Voice says a word wrong | Spell it out in the **spoken** text (`"C S S"`, `"jay son"`) and keep the normal spelling in the subtitle text. |
| Rendering is slow on Windows | That's expected: scenes render one by one. A 40 s Short takes about 2–4 minutes. |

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

**Recommended structures:**
- **Hook-first Short (20–40 s):** full-screen hook card (`Z.hook_scene`, visible from frame 0) → problem → fix → bonus → end card that loops back to the hook. See `examples/hook_wp_enqueue.py`.
- **Classic (35–60 s):** hook (the mistake) → fix (code) → demo/why → extra tip → end card. See `examples/css_clamp.py`.

## 🤖 Use it with Claude (no coding)

Two ready-made **Claude skills** are included. Upload them once and just ask Claude for videos.

| Skill | What it does | Download |
|---|---|---|
| **claude-short-video-generator** | Makes the video (voiceover, captions, music). The whole engine is inside, so nothing else to install. | [⬇ ZIP](https://github.com/Zai39911/claude-short-video-generator/raw/main/dist/claude-short-video-generator.zip) |
| **daily-short-autopost** *(optional)* | Makes a new Short **every day** and **schedules** it on YouTube Shorts, TikTok and your Facebook Page. | [⬇ ZIP](https://github.com/Zai39911/claude-short-video-generator/raw/main/dist/daily-short-autopost.zip) |

**Install in 1 minute:**
1. In Claude, turn on **code execution** (Settings → Capabilities).
2. Go to **Customize → Skills → + → Create skill → Upload a skill** and upload each ZIP (don't unzip them).
3. Ask: *"Make a Short about the CSS `:has()` selector."*

Claude checks the facts, writes the script and scenes, previews the layout, renders the MP4 and writes the title, description and hashtags.

👉 **Full guide with step-by-step setup and fixes: [docs/INSTALL-IN-CLAUDE.md](docs/INSTALL-IN-CLAUDE.md)**

### 📅 Auto-schedule a Short every day (optional)

The **[daily-short-autopost](skills/daily-short-autopost/SKILL.md)** skill adds the full daily workflow: Claude picks a fresh topic, makes a **hook-first** Short, writes the titles and captions, and **schedules** it on **YouTube Shorts, TikTok and your Facebook Page** with [Claude in Chrome](https://claude.com/chrome), in the accounts you're already signed in to. No API keys.

1. Upload both skill ZIPs (above).
2. Install Claude in Chrome and sign in to YouTube Studio, TikTok Studio and Meta Business Suite in that browser.
3. Say: *"Make and schedule today's Short"* with your channel, page, time zone and post time.
4. When it works, ask Claude to make it a **scheduled task** that runs every morning.

It only ever **schedules** posts (never "Publish now") and stops to tell you if a site needs you to sign in. Instagram isn't supported yet.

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
SKILL.md                      Claude skill: make a video
skills/daily-short-autopost/  Claude skill: daily topic + schedule on YouTube, TikTok, Facebook
dist/*.zip                    ready-to-upload skill ZIPs (built by tools/build_skills.py)
examples/hook_wp_enqueue.py   hook-first daily Short example
docs/API.md             helper reference
CHANGELOG.md            release notes
assets/fonts/           bundled open-licence fonts (Poppins, Inter, DejaVu Sans Mono)
```

## ❓ FAQ

**Does it upload to YouTube, TikTok, Instagram or Facebook?** The video engine only makes the MP4. The optional [daily-short-autopost skill](skills/daily-short-autopost/SKILL.md) lets Claude schedule it on YouTube, TikTok and a Facebook Page through Claude in Chrome, using your own signed-in browser and no API keys. Instagram isn't covered yet.

**Do I need a GPU?** No. Kokoro runs on CPU, and a 40-second Short renders in about 1–2 minutes.

**Windows?** Yes. Rendering runs scene by scene on Windows and in parallel on Linux and macOS.

**Do I need to disclose AI on YouTube?** YouTube asks creators to disclose *realistic* altered or synthetic content. Animated explainers with a generic narrator usually don't need it, but read [YouTube's policy](https://support.google.com/youtube/answer/14328491) and decide for your own videos.

## 🤝 Contributing

Pull requests are welcome: new scene helpers, example topics, voices or bug fixes. See [CONTRIBUTING.md](CONTRIBUTING.md).

## 👋 Built by ZaiTech

Created and maintained by **ZaiTech** ([@Zai39911](https://github.com/Zai39911)): web development, WordPress, WooCommerce, Shopify, PHP and Laravel.

- 📺 Coding Shorts made with this tool: [ZaiTech on YouTube](https://www.youtube.com/channel/UCI0puNx7zbNASkA3In5bjlw)
- 💬 Questions or ideas: [open an issue](https://github.com/Zai39911/claude-short-video-generator/issues)

## 📜 License and credits

- Code: [MIT](LICENSE)
- Voice: [kokoro-onnx](https://github.com/thewh1teagle/kokoro-onnx) (MIT) running the [Kokoro-82M](https://huggingface.co/hexgrad/Kokoro-82M) model (Apache-2.0)
- Fonts: [Poppins](https://github.com/itfoundry/Poppins) and [Inter](https://github.com/rsms/inter) (SIL Open Font License 1.1), [DejaVu](https://dejavu-fonts.github.io/) (Bitstream Vera licence). Licences are in `assets/fonts/`.
- "Claude" is a trademark of Anthropic. This project is independent and unofficial.

Please use it responsibly: make accurate, original content and follow each platform's terms and community guidelines.

---

⭐ **If this saves you time, star the repo.** It helps other creators find it.
