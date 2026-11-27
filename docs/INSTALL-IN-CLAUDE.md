# Install the skills in Claude (step by step)

No coding needed. You add two skills to your Claude account, then just ask Claude for videos.

| Skill | What it does | Download |
|---|---|---|
| **claude-short-video-generator** | Makes the video: voiceover, captions, music, 1080×1920 MP4. Includes the whole engine, so nothing else to install. | [⬇ claude-short-video-generator.zip](https://github.com/Zai39911/claude-short-video-generator/raw/main/dist/claude-short-video-generator.zip) |
| **daily-short-autopost** *(optional)* | Picks a topic every day, makes the Short and **schedules** it on YouTube Shorts, TikTok and your Facebook Page. | [⬇ daily-short-autopost.zip](https://github.com/Zai39911/claude-short-video-generator/raw/main/dist/daily-short-autopost.zip) |

The links download the ZIP files directly. **Don't unzip them**: Claude wants the ZIP.

## 1. Turn on code execution
Claude needs it to render videos.
- **Free, Pro, Max:** Settings → Capabilities → turn on **Code execution and file creation** (called **Create and edit files** in the newer Settings layout).
- **Team, Enterprise:** an owner turns on code execution and Skills in Organization settings.

## 2. Upload the skills
1. Go to **Customize → Skills**.
2. Click **+**, then **+ Create skill**, then **Upload a skill**.
3. Choose `claude-short-video-generator.zip`.
4. Repeat for `daily-short-autopost.zip` if you want daily scheduling.
5. Make sure both skills are switched **on** in the list.

## 3. Make your first video
Start a new chat and ask:

> Make a Short about the CSS `:has()` selector.

Claude checks the facts, writes the script, shows you a preview sheet, renders the MP4 and gives you a title, description and hashtags. The first video takes a few extra minutes because the voice model (~90 MB) downloads once.

Want your own brand? Say: *"Use my brand: name ZaiTech, letter Z, colours #22D3EE and #8B5CF6, end card 'Need help with your website?'"*

## 4. Optional: post a Short every day automatically
1. Install **[Claude in Chrome](https://claude.com/chrome)** and, in that Chrome, sign in to **YouTube Studio**, **TikTok Studio** and **Meta Business Suite** (for your Facebook Page).
2. In a chat with Claude in Chrome connected, say:
   > Make and schedule today's Short. My channel is …, my Facebook Page is …, post at 9:00 AM Asia/Karachi.
3. Check the three scheduled posts once. When it works, ask Claude to **turn it into a scheduled task** that runs every morning.

The skill only ever **schedules** (never "Publish now"), never types passwords, and stops to tell you if a site needs you to sign in. Instagram isn't supported yet.

## Using Claude Code instead?
Clone the repo and open it in Claude Code; it reads `SKILL.md` directly:
```bash
git clone https://github.com/Zai39911/claude-short-video-generator
cd claude-short-video-generator
pip install -r requirements.txt
claude
```
Or unzip both ZIPs into `~/.claude/skills/`.

## Problems?
| Problem | Fix |
|---|---|
| Upload says the skill is invalid | Upload the ZIP itself, not an unzipped folder, and don't re-zip it. |
| Claude doesn't use the skill | Check it's switched on in Customize → Skills, and mention "Short" or "video" in your request. |
| Voice model download fails | Your Claude settings must let code reach github.com and pypi.org. |
| Scheduling stops at a sign-in page | Sign in to that site in the Chrome connected to Claude, then ask again. |
