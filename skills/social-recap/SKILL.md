---
name: social-recap
description: Turn one public Instagram and Threads profile into a look-back notebook for a date range that the user gives, with a cover, a numbers page (stat tiles, posting hours, weekdays, word cloud) and a timeline, plus a 9:16 story card and a 1:1 post card to share it. Use this whenever the user asks for a recap, look-back, year in review, monthly or yearly summary, "wrapped", or stats of an Instagram or Threads account between two dates, even when they do not say "notebook" or name both sites. It reads the posts through the user's signed-in ego-browser and analyzes them only on this Mac.
license: MIT
compatibility: macOS only. Needs python3, swift (Xcode command line tools), playwright-cli, and the ego-browser CLI from ego lite (github.com/citrolabs/ego-lite), signed in to Instagram and Threads. Needs network access to instagram.com and threads.com.
metadata:
  author: 21-BreakinCode
  version: "1.0.0"
---

# social-recap

The skill reads one profile's posts, Instagram story highlights and Threads posts for a date range, and builds a small static site in the planner-notebook look of `assets/notebook.css`: graph paper, colored tabs on the right edge, a red stamp, taped photos.

```
probe.sh <link> [<link>]  which sources exist: IG profile, its highlights, Threads    one JSON line
recap.sh 2026-11-01 2026-11-30 <link> [<link>]   (SOURCES=posts,highlights,threads)
  links.py         profile links to handles                                    {"ig", "threads"}
  scrape.sh        ego-browser scrolls each profile, saves raw API responses   raw/{ig,highlights,threads}/
  parse.py         one schema, one handle, only dates in range                 posts.json
  fetch_media.py   first image of each post; OCR on caption-less story frames media/, posts.json
  analyze.py       counts, hours, weekdays, streak, words (Apple NLTokenizer)  stats.json
  build_notebook   index.html, numbers.html, timeline.html, share/card.html
  cards.sh         playwright-cli renders the card                             share/story-9x16.png, share/post-1x1.png
```

## Inputs

Ask for anything missing before you start:

- The profile link. Ask the user to paste it, for example `https://www.instagram.com/nasa/` or `https://www.threads.com/@nasa`. One link is enough. Give a second link only when the Threads name differs from the Instagram name. A bare `@handle` also works and counts as Instagram. A post, reel or highlight link does not work: ask for the profile link.
- The start date and the end date, as `YYYY-MM-DD`. Both days are included. Dates use the time zone of this Mac.
- The output folder. The default is `out/social-recap/<handle>_<start>_<end>/`, under the current working folder. If that folder is a git repository, make sure that `out/` is in its `.gitignore`, so the scraped posts never get committed.

## Steps

1. Make sure that `ego-browser`, `playwright-cli`, `swift` (Xcode command line tools) and `python3` are on the PATH. Run `ego-browser skill` once and read its guide if you have not used ego-browser in this session.
2. Make sure that the user is signed in to instagram.com and threads.com in ego-browser. A logged-out browser hits a login wall, and `scrape_feed.mjs` stops with the message `login wall, sign in to this site in ego-browser first`. Ask the user to sign in, then run the step again. Never ask for the password.
3. Find the sources. `<skill_dir>` is the folder that holds this `SKILL.md`:

   ```bash
   <skill_dir>/scripts/probe.sh https://www.instagram.com/nasa/
   ```

   It prints `{"ig": {"handle", "status", "highlights"}, "threads": {"handle", "status", "guessed"}}`. `status` is `found`, `not_found` or `login_wall`. `guessed: true` means the user gave no Threads link, so the probe tried the Instagram name on Threads.
4. Ask the user which sources to include, as one multiple-choice question. List only the sources with `status: found`, and check all of them by default: Instagram posts, the story highlights (give the count), and the Threads profile. For a guessed Threads profile, name it (`threads.com/@nasa`), so the user can say that it is someone else. If a source has `login_wall`, go back to step 2.
5. Run the whole pipeline with the chosen sources. The output goes under the current working folder:

   ```bash
   SOURCES=posts,highlights,threads <skill_dir>/scripts/recap.sh 2026-11-01 2026-11-30 https://www.instagram.com/nasa/
   ```

   Each step prints one JSON line. To rebuild after a code change without a new scrape, run it again with `SKIP_SCRAPE=1`. To pick the output folder, set `OUT_DIR`.
6. Read the `parse.py` line. `in_range` is the post count of the notebook. If it is 0, the profile has no posts in that range, or the scroll stopped too early. `scrape_feed.mjs` scrolls until one scroll brings only posts older than the start date, at most 60 scrolls. For a range longer than about a year on a busy account, raise `maxScrolls` in `scrape.sh`.
7. Open `index.html` through a local server (`python3 -m http.server --directory <out_dir>`) and look at the cover, the numbers page and the timeline. Check that the word cloud is not full of filler words. To remove a filler word, add it to `assets/stopwords.txt` and rebuild with `SKIP_SCRAPE=1`.
8. Show the user the two cards in `share/`. The story card keeps its bottom 300 px free for the Instagram link sticker.

Optional pages. The personal notebook that this skill comes from also has pages that need a human reading of the posts: themes of the mind, the people who appear, what the writer values, and wishes for next year. A script cannot write them. If the user asks for them, read `posts.json` yourself and write each page by hand with the same `notebook.css` parts (`.note` sticky notes, `.quote`, `.photo`), and add a tab for it in `nav.tabs` on every page.

## Privacy

- Read only public profiles, or the user's own account. Do not scrape a private account, even when the signed-in browser can see it.
- The scrape only reads. It never likes, follows, comments or posts.
- All analysis runs on this Mac: Apple NaturalLanguage splits the words and Apple Vision reads story frames. Never send post text or images to a translation, NLP or AI web service.
- Keep the output folder out of git. Ask before you publish a notebook of someone else's profile anywhere, because the photos and text belong to that account.

## Files

Every file of the skill is listed here. Some installers copy only the files that `SKILL.md` names.

- `scripts/probe.sh` and `scripts/probe.mjs`: check which sources exist before the scrape. They only open pages.
- `scripts/links.py`: turns profile links into handles. `probe.sh` and `recap.sh` call it.
- `scripts/recap.sh`: runs every step below in order.
- `scripts/scrape.sh`: runs `scripts/scrape_feed.mjs` and `scripts/scrape_highlights.mjs` in ego-browser. ego-browser scripts get no arguments, so `scrape.sh` writes the config into `__CONFIG__`.
- `scripts/parse.py`, `scripts/fetch_media.py`, `scripts/analyze.py`, `scripts/build_notebook.py`, `scripts/cards.sh`: the pipeline steps in the diagram.
- `scripts/ocr.swift` (Apple Vision) and `scripts/tokenize.swift` (Apple NaturalLanguage): called by `fetch_media.py` and `analyze.py`.
- `scripts/test_recap.py`: the unit tests. Run `python3 -m unittest discover -s <skill_dir>/scripts -p 'test_*.py'`.
- `assets/notebook.css`, `assets/recap.css`, `assets/wordcloud.js`, `assets/card.html`, `assets/stopwords.txt`.
- `assets/fonts/bricolage-grotesque-latin.woff2`, `assets/fonts/bricolage-grotesque-latin-ext.woff2`, `assets/fonts/OFL.txt`: Bricolage Grotesque, SIL Open Font License 1.1.
- `posts.json` schema: `{start, end, ig, threads, posts: [{source: ig|highlight|threads, id, date: "YYYY-MM-DDTHH:MM", text, media: [url]}]}`.
