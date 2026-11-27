# Changelog

All notable changes to this project are documented here.
Format: [Keep a Changelog](https://keepachangelog.com/en/1.1.0/) · Versioning: [SemVer](https://semver.org/).

## [Unreleased]

### Added
- `skills/daily-autopost/SKILL.md`: optional daily workflow skill. Claude picks a topic, makes a hook-first Short and schedules it on YouTube Shorts, TikTok and a Facebook Page through Claude in Chrome (no API keys).

### Changed
- Renamed the project to **Claude Short Video Generator** (`claude-short-video-generator`) to reflect that one video works on YouTube Shorts, TikTok, Instagram Reels and Facebook Reels. Old GitHub links redirect automatically.

## [1.0.0] - 2026-11-23

### Added
- `shortgen/engine.py`: rendering engine for 1080×1920, 30 fps vertical Shorts.
  - Branded background, header and end card driven by `brand.json`.
  - Drawing helpers: animated titles (auto-fit), code cards with typing effect and token highlights, browser mockups, chips, tick/cross badges, dashed boxes, gradients.
  - Built-in mobile safe zone: content kept inside x 108–972 and above y 1536.
- Kokoro TTS voiceover (local, free). Scene lengths come from the narration so visuals stay in sync.
- Word-by-word subtitles synced to each spoken sentence.
- Procedurally generated, royalty-free background music mixed under the voice.
- Contact sheet preview (`python file.py sheet`) to check layout before the full render.
- `finalize()` writes the final MP4 plus a small (<3.8 MB) copy for upload tools with size limits.
- Cross-platform rendering: parallel on Linux/macOS, sequential on Windows.
- Examples: `examples/css_clamp.py` (the demo video) and `examples/_template.py`.
- `SKILL.md` so Claude can write and render videos with the repo.
- Docs: README, `docs/API.md`, CONTRIBUTING, bundled open-licence fonts with their licences.
- GitHub Actions CI that installs the project and renders a preview sheet on every push.
