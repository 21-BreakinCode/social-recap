# Working on this repository

This repository holds one Agent Skill, `skills/social-recap/`, in the open Agent Skills format (https://agentskills.io/specification). Claude Code, Codex, pi, Hermes and other agents that read `SKILL.md` folders load it.

## Rules

- Keep the skill portable. Paths in `SKILL.md` are relative to the skill folder. Do not write a path that only one agent uses, such as `.claude/skills/`.
- List every new file of the skill in the "Files" section of `SKILL.md`. Some installers, for example Hermes, copy only the files that `SKILL.md` names.
- Keep the `SKILL.md` frontmatter valid: `name` matches the folder name, and `description` is 1024 characters at most.
- Never commit scraped posts. `out/` is in `.gitignore`.
- Analysis stays on the Mac. Do not add a call to a web service for post text or images.

## Checks

Run both before you commit:

```sh
python3 -m unittest discover -s skills/social-recap/scripts -p 'test_*.py'
uvx --from skills-ref agentskills validate skills/social-recap
```
