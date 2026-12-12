# social-recap

social-recap is an Agent Skill. It turns one public Instagram and Threads profile into a look-back notebook for a date range that you give. You also get a 9:16 story card and a 1:1 post card to share it. Everything runs on your Mac.

<p>
  <img src="docs/sample-post-1x1.png" width="360" alt="1:1 post card for the sample account @sample.recap, with a word cloud and a photo">
  <img src="docs/sample-story-9x16.png" width="202" alt="9:16 story card for the sample account @sample.recap">
</p>

The cards above show `@sample.recap`, a fictional account. Its photos are CC0 photos from Openverse.

Demo video: pending.

## What you get

```
"Recap instagram.com/nasa for November 2026"
        │
        ▼
out/social-recap/nasa_2026-11-01_2026-11-30/
├── index.html        cover: the handle, the dates, the post count
├── numbers.html      stat tiles, posting hours, weekdays, word cloud
├── timeline.html     every post in order, with its first photo
└── share/
    ├── story-9x16.png
    └── post-1x1.png
```

The notebook uses a planner look: graph paper, colored tabs on the right edge, a red stamp, and taped photos.

## Requirements

- macOS. The skill uses Apple NaturalLanguage to split words and Apple Vision to read text in story frames.
- `python3` and `swift` (Xcode command line tools: `xcode-select --install`).
- `playwright-cli` (`npm install -g @playwright/cli`). It renders the share cards.
- The `ego-browser` CLI from [ego lite](https://github.com/citrolabs/ego-lite). The skill reads posts through this browser, so you must sign in to instagram.com and threads.com in it first. The skill never asks for your password.
- An agent that loads Agent Skills, for example Claude Code, Codex, pi or Hermes.

## Install

The skill follows the open [Agent Skills](https://agentskills.io/specification) format. A skill is a folder with a `SKILL.md` file. This repository keeps it in `skills/social-recap/`. Pick one method.

### With an installer (most agents)

The [`skills` CLI](https://github.com/vercel-labs/skills) installs the skill for Claude Code, Codex, Cursor, OpenCode and other agents:

```sh
npx skills add 21-BreakinCode/social-recap
```

Add `-g` to install it for your user instead of the current project.

### Claude Code plugin

```text
/plugin marketplace add 21-BreakinCode/social-recap
/plugin install social-recap@social-recap
```

### By hand

Clone the repository once, then link the skill folder into the folder that your agent reads:

```sh
git clone https://github.com/21-BreakinCode/social-recap.git ~/src/social-recap
```

| Agent | Command |
|---|---|
| Codex, pi, and other agents that read `~/.agents/skills/` | `mkdir -p ~/.agents/skills && ln -s ~/src/social-recap/skills/social-recap ~/.agents/skills/social-recap` |
| Claude Code | `mkdir -p ~/.claude/skills && ln -s ~/src/social-recap/skills/social-recap ~/.claude/skills/social-recap` |
| Hermes | Add `~/src/social-recap/skills` to `skills.external_dirs` in `~/.hermes/config.yaml` |

To update the skill later, run `git -C ~/src/social-recap pull`.

## Use

Paste the profile link and the dates to your agent, for example:

> Make a recap of https://www.instagram.com/nasa/ from 2026-11-01 to 2026-11-30.

The agent opens the profile and finds what it can read: the Instagram posts, the story highlights, and a Threads profile with the same name. It asks you which of them to include. Give a second link, such as `https://www.threads.com/@name`, when the Threads name is different. Then it runs the pipeline and shows you the notebook and the two cards. To rebuild after you change a stop word or the look, ask it to rebuild without a new scrape.

## Privacy

- The skill reads only public profiles, or your own account. It does not read a private account, even when your browser can see it.
- The scrape only reads. It never likes, follows, comments or posts.
- All analysis runs on your Mac. Post text and images never go to a translation, NLP or AI web service.
- The output folder holds other people's photos and words. Keep it out of git, and ask the account owner before you publish a notebook of their profile.

## Develop

Run the unit tests and the format check before you commit:

```sh
python3 -m unittest discover -s skills/social-recap/scripts -p 'test_*.py'
uvx --from skills-ref agentskills validate skills/social-recap
```

`AGENTS.md` has the rules for agents that change this repository.

## License

The code is under the MIT License, in `LICENSE`. The Bricolage Grotesque font in `skills/social-recap/assets/fonts/` is under the SIL Open Font License 1.1, in `skills/social-recap/assets/fonts/OFL.txt`.
