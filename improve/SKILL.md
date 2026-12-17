---
name: improve
description: Fixes the one rule behind something I did not like in the
  assistant's behaviour. Changes the smallest amount of text, after my
  approval, and logs the change. Only I start it, with /improve.
disable-model-invocation: true
---

What I did not like: $ARGUMENTS. If this is empty, ask me what happened.

1. Find the rule behind it. Search only these files: CLAUDE.md,
   assistant/*.md and .claude/skills/*/SKILL.md.
2. Pick the one file that holds that rule. If two files seem to hold it,
   or no file holds it, tell me what you found and ask which file to use.
3. Propose the smallest change that fixes it: one line or one sentence if
   that is enough. Do not reword other rules.
4. Show me the file path, the old text and the new text, each in its own
   block. Say in one sentence why this change fixes what I did not like.
5. Wait for my approval. If I say no or ask for changes, go back to step 3.
   Do not edit anything before I say yes.
6. Apply the change to that one file only. Never copy the rule into a
   second file. If another file needs the rule, it should point to the
   file that holds it.
7. Add an entry at the bottom of assistant/assistant-changelog.md:
   `## YYYY-MM-DD`, then the file, what changed (old → new) and why.
   If the changelog does not exist, tell me you will create it first.
8. Tell me what you changed and where.
