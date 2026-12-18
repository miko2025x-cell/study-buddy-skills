---
name: report
description: Builds or updates a project report from the evidence in my
  vault, as an expanded note and a one-page concise note, ready for PDF
  export. Works for any project file. Only I start it, with /report.
disable-model-invocation: true
---

Project file: $ARGUMENTS
If this is empty, list the project files under `Projects/` and ask me
which one. Flags come first, in any order: `PDF` also makes a PDF (see
Finish); without it, write only the .md files. `FINAL` finishes the
report (see Finish). `GITHUB` puts the long file texts on GitHub
(see 7). Drop the flags; if the rest names more than a project file, it
is an extra wish from me.

Names: `<project>` = the project file's name without `.md`. All output goes
next to the project file:
- `<project> Report.md`: expanded report, exactly the deliverables.
  Every later run writes a new version, `<project> Report_01.md`, then
  `_02` and so on: start from a copy of the highest version, change only
  what this run needs (new evidence, my extra wish), and keep every text
  I wrote or edited exactly as it is. Never change an older version.
- `<project> Report - Concise.md`: one page to read in 2 minutes.
- `<project> Report Plan.md`: what is left before export.

## 1. Find the evidence (read only, change nothing)

- Stages and what to include: read them from the project file only (each
  stage's Deliverables part and the Submission part). Never assume stage
  names or deliverables from another project.
- Related notes: notes tagged `PR`, and notes that link to the project
  file or that it links to. Also search the exercise notes (where the
  course map files them) for each stage's key terms, and list the ones
  with no tag and no link in the plan as "maybe related"; use them only
  after my yes. If it is unclear whether a note belongs to this
  project, ask me.
- Also look at my vault's standing files when a deliverable names them
  (for example `CLAUDE.md`, files in `assistant/`, skills in
  `.claude/skills/`, a learning log or a changelog).
- Skip `zz Archive/`, `private/` and any `.bak` file.

## 2. Show me a plan, then wait

For each stage: the deliverable as the project file words it, the
evidence you found (note, file or screenshot) and what is missing. When
the report already exists, also what you will cut or add. Wait for my yes
before writing.

## 3. Write `<project> Report.md` (expanded)

- Top: `# <project title>: Project Report`, then `Name: TODO`, today's
  date, the picture the project file embeds (if any) as
  `![[name.png|600]]` right under the date (if it embeds none, warn me
  in the plan and in the Report Plan: add an official or generated
  project picture to the project file), then `### Overview` with
  2-3 plain sentences on what I built and how I tested it (from the
  concise key ideas; I review it myself), then a table of contents: one
  heading link per stage, like `[[#1. Stage name|1. Stage name]]`, so it
  is clickable, and a last link `[[#Appendix|Appendix]]`. All of it
  stays on page 1; the PDF CSS centers and sizes the picture.
- One `## ` heading per stage, named as in the project's Submission list
  (the PDF snippet starts a new page at each `## `). Use `###` inside.
- Order in each stage: `### In plain words` (2-3 simple sentences: what
  this is and why it matters, for a friend with no IT background; no
  jargon, or explain the term in the same sentence; built from the
  stage's key idea in the concise version, as plain text with no
  callout; I review it myself), then
  `### What I did` (1-3 sentences in first person, from my notes: what I
  built, how I tested it), then the evidence, then the judgment. Every
  piece of evidence has one short lead-in sentence above it (what it
  shows).
- Only what the stage's Deliverables ask for, nothing more: no setup
  steps, no extra screenshots, no whole files the stage does not ask for.
  Changes to this /report skill get no section in the report (no
  "Changes to /report" in any stage); only the full changelog in the
  appendix lists them.
- File texts the deliverables ask for: always paste, never embed (skills
  sit in a hidden folder and embeds change later).
  - Up to ~15 lines: the current text in a ```` ```text ```` block in the
    stage.
  - Longer (CLAUDE.md, skills, the changelog): in the stage, 2-3
    sentences on what the file does, at most 6 key lines as an excerpt,
    and a link like `[[#A1 CLAUDE.md|full text: Appendix A1]]` on the
    first line under the file's heading, before the sentences. The full
    text goes under `## Appendix` at the end, one `### A<n> <file name>`
    per file. For my own tool's skill: the same, never the whole skill
    in the stage. With `GITHUB`: links instead of full texts (see 7).
  - Changelog: in a stage only the entries that stage is about; the full
    changelog in the appendix, one block per `##` section.
- Code blocks only for real file text or commands. In pasted file text,
  drop empty lines and leading spaces, so a short file fits on one page. A log with one line
  per entry becomes a table (Learning Log: Date | Learned | Asked AI |
  Still unclear), so it wraps in the PDF.
- Screenshots: embed the ones already in my notes as `![[name.png|600]]`.
  Open and look at each one before you write about it. A caption in
  italics goes under it, at most ~12 words, so it fits on one line. If it already shows what the
  deliverable asks, no todo; if not, the todo names exactly what is
  missing.
- Very tall screenshots (height over 1.4 × width) may be split in two.
  Three checks, all must pass:
  1. Script: `py -3 .claude/skills/report/scripts/split_tall.py
     --preview "%TEMP%\report-previews" <image>`. It finds a cut only in a
     gap of plain page background, never through text or a box, and says
     KEEP when there is none. KEEP means no split.
  2. You: open the preview and judge the red cut. Reject it if it
     separates a heading, label or question from what follows, or splits
     one message or list. If you reject it, keep the screenshot whole.
  3. Me: show me the preview and your reason, wait for my yes, then run
     the script again with `--write` instead of `--preview`. It writes
     `<name> (part 1).png` and `(part 2)`, and never changes the original.
     Embed both parts, caption under part 2.
- Tables from other notes: paste the table, do not embed the note.
- Show, do not describe: quote old and new answers and texts.
  Never invent a result, a test, a date or a screenshot.
- Missing evidence: `> [!todo] ...`, short, concrete, first person, about
  my vault, like `> [!todo] Add my task sentence for /report`. Never copy
  wording from the project file. Steps go only to the Report Plan.
- Judgments a stage asks for: write a draft from my evidence only (my
  notes, test results, changelog, log), and name the source of each
  point. Write it as plain text with no callout; I review it myself.
  If my evidence is too thin for a judgment, write only the todo line.
  Do not draft my closing reflection: leave it a todo.
- My own task stage: if my evidence shows the task, draft the sentence
  "When I ..., I want my assistant to ..." and why it is a skill, rule or
  file, with the judgment draft. Never invent a test I did
  not run.

## 4. Write `<project> Report - Concise.md` (one page)

- Top: `# <project title>: Concise`, then my name and the date.
  No table of contents.
- One `### ` heading per stage (not `## `, so it stays on one page).
- Under each: 2-3 lines with the key idea, what the stage teaches, as
  plain text with no callout; I review it myself. Only ideas my evidence
  shows.
- Then one short line on what the evidence shows, and one piece of
  evidence: one screenshot as `![[name.png|300]]` with a caption, or one
  code block of at most 6 lines.
- A stage with no evidence yet: one todo line, nothing else.

## 5. Privacy check

Before saving, check what you pasted for names of other people, email
addresses, passwords, keys or tokens. List anything suspicious for me
instead of pasting it. Remind me to check screenshots myself.

## 6. Finish

- List every open todo, grouped by stage, and write the same list to
  `<project> Report Plan.md`: for each todo, the steps to finish it and
  the note or file where the evidence will go. List every draft judgment
  and draft key idea there too, as "check and rewrite". Do not link this
  file from either report, so it stays out of the PDF.
- Say the reports are not ready to export while any `[!todo]` is left in
  them.
- PDF (only with `PDF`): after saving the new report version, run
  `py -3 .claude/skills/report/scripts/md_to_pdf.py "<report>.md"`. It
  writes `<report>.pdf` next to it and prints the page count. Then do
  the layout check on it, looking at every page in the browser pane.
- FINAL (only with `FINAL`): if the plan has no changes, write no new
  version. List every older version next to the project file
  (`<project> Report.md`, `Report_NN.md` and their .pdf, not the
  Concise report or the plan) and wait for my yes. Then move them to the
  Recycle Bin, and rename the newest .md and .pdf to
  `<project> Report_FINAL.md` and `.pdf`. A later run starts from
  `Report_FINAL.md`.
- After the first run on a project (it wrote `<project> Report.md`),
  end with a reminder: `/report PDF <project>` also makes the PDF,
  `/report PDF FINAL <project>` keeps only the final version, and
  `/report GITHUB <project>` puts the long file texts on GitHub.
- Layout check: on that PDF, or when I give you an exported PDF, read it page by page
  and list each problem with its page number: a caption or a few lines
  alone on a page, a heading at the bottom of a page, a page more than
  half empty, a code block split over two pages. Fix in this order:
  shorter caption, fewer empty lines, smaller screenshot (`|500` or
  less), cut text the stage does not need. A smaller font means changing
  `.obsidian/snippets/report-pdf.css`: ask me first.
- Export reminder: enable the `report-pdf` CSS snippet, then export
  with the Better Export PDF plugin (A4, outline bookmarks on), which
  keeps the table of contents clickable. Links between notes do not
  work in the PDF.

## 7. GitHub (only with `GITHUB`)

Do this after my yes on the plan, before writing the report.
1. Check: run `gh auth status`. If gh is missing or not logged in, show
   me 3 steps: `winget install --id GitHub.cli` (and
   `winget install --id Git.Git` if `git` is missing too), then
   `gh auth login` (it opens the browser, where I sign in or make a free
   account), then run `/report GITHUB <project>` again. Write the report
   as without `GITHUB`, with the full Appendix, and say at the end that
   GitHub was skipped. Stop here.
2. Repo: one per project. If the Report Plan names a repo from an
   earlier run, reuse it. Otherwise propose `<project-slug>-report`
   (lowercase, hyphens) and ask me: this name or another, public or
   private (private links open only for me, not for a teacher). Create
   it with `gh repo create`, and write its URL at the top of the Report
   Plan.
3. Files: only the files whose full text goes to the Appendix (CLAUDE.md,
   skills, the changelog, other long file texts), current text, same
   names and folders as in my vault, plus a short `README.md`: the
   project title and one line per file on what it does. Work in a fresh
   clone in `%TEMP%\report-github\<repo>`, with its git author set to my
   GitHub login and `<id>+<login>@users.noreply.github.com`, so my
   email stays private.
4. Safety before every push: scan every file for passwords, keys,
   tokens, email addresses, phone numbers, real names other than mine
   and paths with my user name. Show me what you found and the full file
   list, then wait for my yes. Never push without it. Never push
   anything from `private/`, `zz Archive/` or a `.bak` file.
5. Push, take the commit hash, and link to it, not to main:
   `https://github.com/<user>/<repo>/blob/<commit>/<path>`, so the report
   shows the version I handed in.
6. Report: under each long file's heading, the first line is
   `[full text on GitHub](<link>)` instead of the Appendix link; keep the
   2-3 sentences and the excerpt. `## Appendix` becomes a list: one line
   per file, its name, what it does and its link. No full file texts.
7. A later run with `GITHUB` pushes a new commit to the same repo and
   updates every link to the new commit.

Run it again later: write the next version of the expanded report (see
Names), update the concise report and the plan, keep everything I wrote
myself (judgments, reflection, edited text), and show me the changes
before you save them.
