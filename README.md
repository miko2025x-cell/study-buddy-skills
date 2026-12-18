# Study Buddy Skills

Four Claude Code skills from my learning assistant, built in a course
project. They run in Claude Code on an Obsidian vault of course notes.

## Skills

| Command | What it does |
| --- | --- |
| `/quiz <topic>` | Asks five questions one at a time, says if each answer is right, partly right or wrong, then lists what to review. |
| `/explain <topic>` | Explains a topic in the style set in `assistant/how-i-learn.md`, with one example from `assistant/about-me.md`, and ends with a check question. |
| `/improve <what you did not like>` | Finds the one rule behind it in `CLAUDE.md`, `assistant/*.md` or a skill, shows the old and new text, waits for your yes, then logs the change in `assistant/assistant-changelog.md`. |
| `/report [PDF] [FINAL] [GITHUB] <project>` | Builds a project report from your notes: an expanded report, a one-page summary and a plan of what is left. `PDF` also makes a PDF; `FINAL` keeps only the final version; `GITHUB` puts the long file texts in a GitHub repo and links the report to that exact commit. |

`/improve` and `/report` start only when you type them.

## Install

Copy the skill folders into `.claude/skills/` in your vault, then start a
new Claude Code session.

## What they expect

- `/quiz` and `/explain`: `assistant/glossary.md`; `/explain` also
  `assistant/how-i-learn.md` and `assistant/about-me.md`.
- `/improve`: `assistant/assistant-changelog.md` (it offers to create it).
- `/report`: projects under `Projects/`; for PDFs, Python 3 (`py -3`),
  Pillow and Microsoft Edge on Windows, plus the `report-pdf.css`
  snippet in `.obsidian/snippets/`, which is not in this repo. For
  `GITHUB`, the GitHub CLI (`gh`), signed in; if it is missing, the skill
  shows the setup steps and writes the report without GitHub.

## License

MIT, see `LICENSE`.
