# social-recap

English | [繁體中文](README.zh-TW.md)

social-recap is an Agent Skill. You give it an Instagram and Threads profile and a date range, for example one month or a whole year. It makes a look-back notebook of the posts in that range, such as a monthly recap or a year in review. It also makes a 9:16 story card and a 1:1 post card that you can share. All the work runs on your Mac.

<p>
  <img src="docs/sample-post-1x1.png" width="360" alt="1:1 post card for the sample account @sample.recap, with a word cloud and a photo">
  <img src="docs/sample-story-9x16.png" width="202" alt="9:16 story card for the sample account @sample.recap">
</p>

The cards above show `@sample.recap`, a fictional account. Its photos are CC0 photos from Openverse.

[![Watch the 27 s demo video on YouTube](https://img.youtube.com/vi/4y5v6CHDVvE/maxresdefault.jpg)](https://youtu.be/4y5v6CHDVvE)

The image links to the 27 s demo video on YouTube.

See a real result: [a yearly review built from nine years of my own posts](https://21-breakincode.com/demos/social-recap/yearly).

## Contents

- [What you get](#what-you-get)
- [Requirements](#requirements)
- [Install](#install)
  - [Paste to your agent](#paste-to-your-agent)
  - [With an installer](#with-an-installer-most-agents)
  - [Claude Code plugin](#claude-code-plugin)
  - [By hand](#by-hand)
- [Use](#use)
- [Privacy](#privacy)
- [Develop](#develop)
- [License](#license)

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

The notebook looks like a paper planner. It has graph paper, colored tabs on the right edge, a red stamp and taped photos.

## Requirements

- macOS. The skill uses Apple NaturalLanguage to split words and Apple Vision to read text in story frames.
- `python3` and `swift` (Xcode command line tools: `xcode-select --install`).
- `playwright-cli` (`npm install -g @playwright/cli`). It renders the share cards.
- The `ego-browser` CLI from [ego lite](https://github.com/citrolabs/ego-lite). The skill reads the posts through this browser. Before you use the skill, sign in to instagram.com and threads.com in ego lite. The skill never asks for your password.
- An agent that loads Agent Skills, for example Claude Code, Codex, pi or Hermes.

## Install

The skill uses the open [Agent Skills](https://agentskills.io/specification) format. In this format, a skill is a folder with a `SKILL.md` file. This repository keeps the skill in `skills/social-recap/`. Use one of the four methods below.

### Paste to your agent

Copy this text and paste it to your agent, for example Claude Code, Codex, pi or Hermes. The agent installs the skill for you and tells you what is missing.

```text
Install the social-recap Agent Skill from https://github.com/21-BreakinCode/social-recap.
1. Read the "Install" section of its README.
2. Pick the install method that fits you, the agent that runs this prompt, and install the skill for my user account.
3. Make sure that these commands work on this Mac: python3, swift, playwright-cli, ego-browser.
   Tell me how to install each command that is missing. Do not install them without my yes.
4. Tell me the folder where the skill is now, and how to start it.
```

### With an installer (most agents)

The [`skills` CLI](https://github.com/vercel-labs/skills) installs the skill for Claude Code, Codex, Cursor, OpenCode and other agents:

```sh
npx skills add 21-BreakinCode/social-recap
```

To install the skill for your user account and not only for the current project, add `-g`.

### Claude Code plugin

```text
/plugin marketplace add 21-BreakinCode/social-recap
/plugin install social-recap@social-recap
```

### By hand

Clone the repository one time:

```sh
git clone https://github.com/21-BreakinCode/social-recap.git ~/src/social-recap
```

Then link the skill folder into the folder that your agent reads:

| Agent | Command |
|---|---|
| Codex, pi, and other agents that read `~/.agents/skills/` | `mkdir -p ~/.agents/skills && ln -s ~/src/social-recap/skills/social-recap ~/.agents/skills/social-recap` |
| Claude Code | `mkdir -p ~/.claude/skills && ln -s ~/src/social-recap/skills/social-recap ~/.claude/skills/social-recap` |
| Hermes | Add `~/src/social-recap/skills` to `skills.external_dirs` in `~/.hermes/config.yaml` |

To update the skill later, run `git -C ~/src/social-recap pull`.

## Use

Paste the profile link and the dates to your agent, for example:

> Make a recap of https://www.instagram.com/nasa/ from 2026-11-01 to 2026-11-30.

The agent then does these steps:

1. It opens the profile and finds the sources that it can read: the Instagram posts, the story highlights, and a Threads profile with the same name.
2. It asks you which sources to include.
3. It reads the posts, builds the notebook, and shows you the notebook and the two cards.

For a year in review, give the first and the last day of the year, for example `2026-01-01` to `2026-12-31`. In a test on `@nasa` for 2026, the skill read all 314 Instagram posts of the year. Threads stopped giving older posts at 2026-04-11. The site sent no next page, so the notebook had no Threads posts from before that date. If Threads stops before your start date, the agent tells you the date of the oldest post that it got.

If your Threads name is different from your Instagram name, also paste the Threads link, for example `https://www.threads.com/@name`. If you change a stop word or the look, ask the agent to rebuild without a new scrape.

## Privacy

- The skill reads the posts that your signed-in ego-browser can see. That includes your own account, also when it is private. The code does not block a private account of a different person. The skill instructions tell the agent not to read one, also when your browser can show it.
- The scrape only reads. It never likes, follows, comments or posts.
- All analysis runs on your Mac. Post text and images never go to a translation service, an NLP service or an AI web service.
- The output folder holds the photos and the words of the account owner. Keep the folder out of git. Before you publish a notebook of a different person's profile, ask that person.

## Develop

Run the unit tests and the format check before you commit:

```sh
python3 -m unittest discover -s skills/social-recap/scripts -p 'test_*.py'
uvx --from skills-ref agentskills validate skills/social-recap
```

`AGENTS.md` has the rules for agents that change this repository.

## License

The code uses the MIT License, in `LICENSE`. The Bricolage Grotesque font in `skills/social-recap/assets/fonts/` uses the SIL Open Font License 1.1, in `skills/social-recap/assets/fonts/OFL.txt`.
