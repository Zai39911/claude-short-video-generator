---
name: daily-short-autopost
description: Make one coding Short a day with the claude-short-video-generator skill and schedule it on YouTube Shorts, TikTok and a Facebook Page via Claude in Chrome.
---

# Daily Short + auto-schedule — skill

Needs the **claude-short-video-generator** skill installed too: it **makes** the video; this one picks the day's topic, writes the post copy and **schedules** the video on each platform using **Claude in Chrome** in the user's own browser. No API keys or tokens are used: Claude works in the sites the user is already signed in to.

Run it by hand ("make and schedule today's Short") or from a **scheduled task in Claude** (e.g. every day at 8:00) to get one new Short a day.

## Fill in once (ask the user if missing, then reuse)
- `BRAND`: channel/page name, and the `brand.json` to use.
- `TIMEZONE` and `POST_TIME`: e.g. `Asia/Karachi`, `09:00`.
- `PLATFORMS`: any of YouTube, TikTok, Facebook Page.
- `YOUTUBE_CHANNEL`: the channel's Studio upload URL (`studio.youtube.com/channel/<ID>/videos/upload`).
- `FACEBOOK_PAGE`: the exact Page name to post as (check it in the page switcher every time).
- `CTA`: the end-card line, e.g. "Need help with your website? Message <BRAND>."

## 1. Pick today's topic
- One practical **"mistake → fix"** tip the viewer can apply today. Rotate areas (CSS, HTML, JavaScript, PHP, WordPress, WooCommerce, speed, security).
- Aim at the audience's problem, not the function name: "Your site is SLOW because of THIS" beats "How defer works".
- **No repeats**: open YouTube Studio → Content and read the existing titles first.
- Fresh news (a WordPress/PHP security release under 3 days old) beats an evergreen tip.
- **Verify every technical claim** against official docs (MDN, php.net, developer.wordpress.org, wordpress.org/news). Exact versions and dates only. Never invent numbers.

## 2. Make the video
Follow the **claude-short-video-generator** skill, using the **hook-first** format (`examples/hook_wp_enqueue.py`, `Z.hook_scene`, `Z.run(..., hook=True)`), with these rules:
- **Hook first.** Scene 0 is a full-screen hook card that is fully visible at frame 0 (no fade-in): an alert chip (`STOP!`, `WARNING`, `DON'T DO THIS`), 3–8 huge bold words with one word in red or yellow, and a warning icon. It doubles as the thumbnail/cover. One short spoken sentence (< 2.5 s) that matches the words.
- Then 3–4 scenes: problem → fix (code card) → why / bonus tip → end card. **20–40 s total.**
- **Loop ending**: the last spoken line leads back into the hook ("…and stop pasting scripts into header.php") so viewers rewatch.
- Vary the hook tag, accent colour and icon from yesterday's video.
- Check `sheet.png` (the first still must be readable at thumbnail size), render, then check frame 0 of the MP4: `ffmpeg -i X.mp4 -frames:v 1 f0.png`.
- Use the `*_small.mp4` copy (under 3.8 MB) for browser uploads.

## 3. Write the copy
Every title/caption **opens with the same words as the hook card**.
- **YouTube**: title ≤ 70 chars ending in `#shorts`. YouTube rejects `<` and `>` in titles and descriptions, so write "script tags", not `<script>`. Description: 2–3 line problem/fix, the snippet, the CTA, 6–8 hashtags. Tags: 8–12 keywords.
- **TikTok**: hook line, one line of the fix, a short question ("Seen this on your site?"), 6–7 hashtags.
- **Facebook Reel**: title = hook + fix; description like YouTube's (no `#shorts`), ending with a comment question and 3–5 hashtags.

## 4. Schedule (Claude in Chrome)
Load the Chrome tools in one ToolSearch call, including `file_upload`. Open a new tab. Release time = the next `POST_TIME` in `TIMEZONE`. Upload the MP4 with `file_upload` on each site's file input (find it with `find`).

1. **YouTube** (`YOUTUBE_CHANNEL` upload URL): file → title (click, select all, type) → click the description box separately and confirm focus before typing (the title box grows, so fixed coordinates can land in it) → Show advanced settings → tags → "No, it's not made for kids" → altered/synthetic content: **No** for animated explainers with a generic narrator (decide per YouTube's policy) → Next ×3 → Visibility → **Schedule** → date, time, time zone → Schedule. Don't press Escape inside the upload dialog: it closes it (the draft is kept under Content → "Edit draft"). Copy the video link.
2. **TikTok** (`tiktok.com/tiktokstudio/upload`): file → replace the description with the caption → When to post → **Schedule** → date and time → Schedule. Confirm it under Posts.
3. **Facebook Page** (`business.facebook.com`): confirm the page switcher shows `FACEBOOK_PAGE`. Create Reel. Clicking "Add video" opens a native file picker the tools can't use, so first run with `javascript_tool`:
   ```js
   window.__oc = HTMLInputElement.prototype.click;
   HTMLInputElement.prototype.click = function () {
     if (this.type === 'file') { if (!this.isConnected) { this.style.display = 'none'; document.body.appendChild(this); } return; }
     return window.__oc.call(this);
   };
   ```
   Then click Add video, `find` the file input, `file_upload` to it, and restore with `HTMLInputElement.prototype.click = window.__oc`. Title + description → Next → Next → Scheduling options → **Schedule** → date, hour and minute (type each segment) → Schedule → Done.

## Rules
- **Schedule only.** Never "Publish now" / "Share now".
- Never type passwords or codes. If a site asks the user to sign in, a file input refuses the upload, or Chrome isn't connected, don't retry endlessly: send the MP4 and all the copy, and say which platforms are still pending.
- Post only to the account/page the user named. Never change other channel or page settings.
- Make accurate, original content and follow each platform's terms.

## 5. Report
One short message: the topic, the scheduled time on each platform, the YouTube link, anything that failed, and the MP4 attached.
