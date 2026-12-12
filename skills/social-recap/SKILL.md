---
name: social-recap
description: Turn one Instagram and Threads profile (a public profile, or the user's own account) into a look-back notebook for a date range that the user gives. The notebook has a cover, a numbers page (stat tiles, posting hours, weekdays, word cloud) and a timeline. The skill also makes a 9:16 story card and a 1:1 post card to share it. Use this skill when the user asks for a recap, a look-back, a year in review, a monthly or yearly summary, a "wrapped", or the stats of an Instagram or Threads account between two dates. Use it also when the user does not say "notebook" or does not name both sites. The skill reads the posts through the user's signed-in ego-browser and analyzes them only on this Mac.
license: MIT
compatibility: macOS only. Needs python3, swift (Xcode command line tools), playwright-cli, and the ego-browser CLI from ego lite (github.com/citrolabs/ego-lite), signed in to Instagram and Threads. Needs network access to instagram.com and threads.com.
metadata:
  author: 21-BreakinCode
  version: "1.0.0"
---

# social-recap

This skill reads the posts of one profile for a date range. The sources are Instagram posts, Instagram story highlights and Threads posts. The skill builds a small static site in the planner-notebook look of `assets/notebook.css`. The look has graph paper, colored tabs on the right edge, a red stamp and taped photos.

`<skill_dir>` in this file is the folder that holds this `SKILL.md`.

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

Before you start, ask the user for each input that is missing:

- The profile link. Ask the user to paste it, for example `https://www.instagram.com/nasa/` or `https://www.threads.com/@nasa`. One link is enough. Ask for a second link only when the Threads name is different from the Instagram name. A bare `@handle` also works, and the skill reads it as an Instagram name. A post link, a reel link or a highlight link does not work. If the user gives one, ask for the profile link.
- The start date and the end date, in the format `YYYY-MM-DD`. The range includes both days. The dates use the time zone of this Mac.
- The output folder. The default is `out/social-recap/<handle>_<start>_<end>/` in the current working folder. If that folder is a git repository, make sure that `out/` is in its `.gitignore`. Then git never commits the scraped posts.

## Steps

1. Make sure that `ego-browser`, `playwright-cli`, `swift` (Xcode command line tools) and `python3` are on the PATH.
2. If you did not use ego-browser in this session, run `ego-browser skill` once and read its guide.
3. Make sure that the user is signed in to instagram.com and threads.com in ego-browser. If the browser is signed out, `scrape_feed.mjs` stops with the message `login wall, sign in to this site in ego-browser first`. Ask the user to sign in, then run the step again. Never ask for the password.
4. Find the sources that exist. Run `probe.sh` with the link or links that the user gave:

   ```bash
   <skill_dir>/scripts/probe.sh https://www.instagram.com/nasa/
   ```

   The script prints one JSON line: `{"ig": {"handle", "status", "highlights"}, "threads": {"handle", "status", "guessed"}}`. The value of `status` is `found`, `not_found` or `login_wall`. `guessed: true` tells you that the user gave no Threads link. Then the probe tried the Instagram name on Threads.
5. Ask the user which sources to include, in one multiple-choice question. List only the sources that have `status: found`, and select all of them by default. The sources are the Instagram posts, the story highlights (give the count) and the Threads profile. For a guessed Threads profile, give its link, for example `threads.com/@nasa`. Then the user can tell you if it belongs to a different person. If a source has `status: login_wall`, go back to step 3.
6. Run the full pipeline with the sources that the user chose. The output goes into the current working folder:

   ```bash
   SOURCES=posts,highlights,threads <skill_dir>/scripts/recap.sh 2026-11-01 2026-11-30 https://www.instagram.com/nasa/
   ```

   Each step prints one JSON line. To set the output folder, set `OUT_DIR`. To rebuild after a code change without a new scrape, run the same command again with `SKIP_SCRAPE=1`.
7. Read the JSON line of `parse.py`. `in_range` is the number of posts in the notebook. If `in_range` is 0, the profile has no posts in the range, or the scroll stopped too early. `scrape_feed.mjs` stops when one scroll brings only posts that are older than the start date, or after 60 scrolls. For a range longer than about one year on a busy account, increase `maxScrolls` in `scrape.sh`.
   Also read the JSON line of each `scrape_feed.mjs` run. `reachedStart: false` tells you that the site sent no older posts before the start date. Threads can stop like this: in a test on `@nasa`, Threads sent no posts older than about eight months. Tell the user the date of the oldest post of that source in `posts.json`.
8. Serve the output folder with `python3 -m http.server --directory <out_dir>`, and open `index.html`. Look at the cover, the numbers page and the timeline.
9. Make sure that the word cloud does not show many filler words. To remove a filler word, add it to `assets/stopwords.txt`, then rebuild with `SKIP_SCRAPE=1`.
10. Show the user the two cards in `share/`. The story card keeps its bottom 300 px empty for the Instagram link sticker.

## Optional pages

The personal notebook that this skill comes from has more pages. A person must read the posts to write them, so a script cannot make them. The pages are the main themes, the people who appear, what the writer values, and wishes for the next year.

If the user asks for these pages, read `posts.json` and write each page yourself. Use the same `notebook.css` parts: `.note` (sticky notes), `.quote` and `.photo`. Add a tab for each new page in `nav.tabs` on every page.

## Privacy

- Read only public profiles or the user's own account. Do not scrape a private account, also when the signed-in browser can show it.
- The scrape only reads. It never likes, follows, comments or posts.
- All analysis runs on this Mac. Apple NaturalLanguage splits the words, and Apple Vision reads the text in story frames. Never send post text or images to a translation service, an NLP service or an AI web service.
- Keep the output folder out of git. The photos and the text belong to the account owner. Before you publish a notebook of a different person's profile, ask the user.

## Files

This section lists every file of the skill, because some installers copy only the files that `SKILL.md` names.

- `scripts/probe.sh` and `scripts/probe.mjs`: find the sources that exist before the scrape. They only open pages.
- `scripts/links.py`: changes profile links into handles. `probe.sh` and `recap.sh` use it.
- `scripts/recap.sh`: runs all the steps below in order.
- `scripts/scrape.sh`: runs `scripts/scrape_feed.mjs` and `scripts/scrape_highlights.mjs` in ego-browser. ego-browser scripts get no arguments, so `scrape.sh` writes the configuration into `__CONFIG__`.
- `scripts/parse.py`, `scripts/fetch_media.py`, `scripts/analyze.py`, `scripts/build_notebook.py`, `scripts/cards.sh`: the pipeline steps in the diagram.
- `scripts/ocr.swift` (Apple Vision) and `scripts/tokenize.swift` (Apple NaturalLanguage): `fetch_media.py` and `analyze.py` use them.
- `scripts/test_recap.py`: the unit tests. Run `python3 -m unittest discover -s <skill_dir>/scripts -p 'test_*.py'`.
- `assets/notebook.css`, `assets/recap.css`, `assets/wordcloud.js`, `assets/card.html`, `assets/stopwords.txt`.
- `assets/fonts/bricolage-grotesque-latin.woff2`, `assets/fonts/bricolage-grotesque-latin-ext.woff2`, `assets/fonts/OFL.txt`: the Bricolage Grotesque font and its license, the SIL Open Font License 1.1.
- The schema of `posts.json`: `{start, end, ig, threads, posts: [{source: ig|highlight|threads, id, date: "YYYY-MM-DDTHH:MM", text, media: [url]}]}`.
