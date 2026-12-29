---
name: cap5771-unit-builder
description: Use when building or revising a unit or module of the CAP5771 "Introduction to Data Mining" Spring 2027 course site (~/src/2027/cap-f5771-s2027) — goal, takeaway and objectives, vocabulary, course notes, rail page, visual explainer, slides, interactive (including when the author types /design), practice quiz, module page, or the unit's Python page and its "Try it" demonstrations — or when the author asks to "do the next unit", "do Module N", or to repeat the pilot unit's pattern — or when the author gives comments on a unit's notes (an annotated PDF in notes_pdf/, Marked comments, or an HTML review page) or asks to "review the next PDF" or to review a unit's notes.
---

# CAP5771 unit builder

Build one weekly unit of the CAP5771 site, in a fixed order, with fixed checks. The pilot unit is Module 2, "Data types, quality and similarity". Copy its pattern; do not invent a new one.

## Authority

These files are authoritative. This skill puts their rules in order and adds templates. If this skill and one of them disagree, the file wins; then fix this skill.

| File | What it decides |
|---|---|
| `~/src/2027/cap-f5771-s2027/CLAUDE.md` | the unit parts, their order, the verification steps, `/design` |
| `course_site/CLAUDE.md` | the unit folder layout, shortcodes, data files, Hugo rules |
| newest file in `handoffs/`, then `JOURNAL.md` | what is done, what is open, what the author decided |

Read all three at the start of a session. Trust `SNAPSHOT.md` only if its date is not older than the newest `JOURNAL.md` entry.

## Sources: the notes replace the textbook

Students do not use the textbook. The course notes replace it. They are written in our own words, so no copyright is violated.

| Source | Use |
|---|---|
| Lesson deck (`slides/`) | **Start here.** It gives the topics, their order, and many examples. |
| Textbook body (`textbook/`) | Read it before you write the notes. It fills what the deck does not cover, and the source check compares the text with it. |
| Your own knowledge | Only where the deck and the textbook are silent. List each such statement in the report. |
| Invented for the course | The running example and its numbers. |

- Do not cite textbook section numbers to students, and never point them to a Kumar deck: the decks are not ADA compliant, and the site neither links to them nor hosts them. A "Take it further" item points to a source that students can reach and that is accessible, or to nothing.
- **Every link is as specific as possible** (author, 2026-12-27), in notes, panels, slides, explainers and interactives: the section, the step of an interactive with its options (`mode=explore&step=…`), the question (`mode=predict&q=5`), the card topic (`mode=cards&group=…`) or the figure (`#s3`), not the top of a page. Link a whole page only when the sentence is about the whole page. Open each new link to check it.
- The textbook edition matters only for the source check. The staged pages are the 1st edition (2006); the attribution names the 2nd edition (Pearson, 2019).
- The staged pages have printing defects and the author's handwritten margin notes. `references/textbook-defects.md` lists them and the form the notes use. Add each new one you find.

## How the pilot unit was built

Module 2, "Data types, quality and similarity", on 2026-11-11 (times EST, from the session record). Repeat this order, with the two corrections marked.

| # | Time | What was built | From |
|---|---|---|---|
| 1 | 16:19 | Text extracted from textbook Sections 2.1, 2.2, 2.4 and the Lesson 1 and 2 decks | the staged PDFs |
| 2 | 16:19 | Draft goal, takeaway, 9 objectives | the deck text; the textbook headings only |
| 3 | 16:46–17:15 | Vocabulary: headwords with synonyms. Author approved "data object" and "attribute" | the decks; own knowledge |
| 4 | 16:46 | Outline of the notes, 11 sections. Author approved | the decks' order of topics |
| 5 | 17:17 | Script that computes every number of the running example | the invented data |
| 6 | 17:21 | Course notes, as one page with the goal, objectives and vocabulary in its front matter | the decks (topics, order, examples); own memory of the textbook for the rest. **The textbook body was not read** (correction 1) |
| 7 | 17:59–18:00 | Rail page: the page split into `notes.md`, `unit.yaml`, `vocabulary.yaml`; then 12 `section-*.yaml` panels | **the notes**, one panel per notes section |
| 8 | 18:23 | Source check of the notes and vocabulary by a `sonnet` subagent; 9 findings fixed | the textbook text |
| 9 | 18:41–20:53 | Interactive `nearest.html`; first as a claude.ai canvas, then rewritten as HTML (correction 2) | the notes' running example; the numbers script |
| 10 | 20:55 | Explainer, long version (rejected, kept as `…-long.html`) | the textbook body, read in full for the first time; the notes |
| 11 | 21:05–21:17 | Explainer "Who is like C1?"; source check, 2 findings fixed | the notes; the textbook; the author's model posts |

- **Correction 1:** read the textbook body before step 6, not after the notes. The source check found 9 differences because of this gap.
- **Correction 2:** write the interactive as HTML from the start.
- **The rail panels come from the notes, not directly from the slides.** The slides reach the panels through the notes.
- Slides and the practice quiz were not made for the pilot.

## The second unit: what it added

Module 2, "Data preprocessing" (2026-11-12), followed the order of work above with the corrections, and added these patterns:

- **Two datasets** (grocery store and weather stations), because one could not show every step. The author approved the split of the sections between them before the outline.
- **Two explainers**, one per lesson, each on its own question. `materials.explainer` in `unit.yaml` then takes a list of `{file, title}`.
- **Generator scripts** in `build/module-02/` of the workspace (in git; see its `README.md`): `unit_numbers.py` (every number), `build_explainers.py` (both explainers, every figure coordinate from the same data) and `build_interactive.py` (copies the data into the interactive). A fix goes into the script, then the script is rerun.
- **An interactive in stages** (`preprocess.html`): ten algorithms, each stepped through with N; 20 Predict questions, each with a `check()` that recomputes its answer; 30 flash cards.
- **A textbook gap check** after the notes, which found 5 major gaps in the pilot's notes (see step 3d).

## Module 4: a whole module in one session

Module 4 (basic cluster analysis, three units, 2026-11-14) was built past the approval gates, as the author allowed for Modules 3 and 4. It added these patterns:

- **One module, three agents.** I designed the running example and computed the unit 1 numbers myself. Then three forked agents wrote one unit each, in two phases: (1) notes and rail panels; (2) explainer, interactive, slides and quiz. Fresh `sonnet` agents ran the source check and the gap check on each unit's notes, then a second source check on the other parts (`references/verification.md` §3c). I confirmed each quoted finding before I sent the fix back to the unit's agent.
- **The data serves the whole module.** `build/module-04/store_data.py` gives C1–C24 two new attribute sets (shopping: three segments and one outlier; home locations: four neighbourhoods of different density), and reuses age and income as data with no cluster structure. The author chose it from three options.
- **A script checks each displayed formula** against its displayed inputs, not only the numbers script (`check_displayed_unit1.py`, `check_arithmetic_unit2.py`, `unit3_display_check.py`).
- **Predict questions stand alone**, with a Given box and a Derivation (`references/interactive.md`).
- **A practice quiz for the module**, in addition to each unit's quiz (`references/unit-files.md` §7).

## Revising a unit

The first revision of a finished unit added min–max scaling to Module 2 unit 2 (2026-12-05). A new idea touches more than the notes. Work in this order:

1. Read the textbook text for the idea. If the textbook does not have it, the passage is your own knowledge: say so in the report.
2. Add every new number to the unit's numbers script. The lines that the script printed before must not change.
3. Notes: the new passage, its row in "Judging a step" (or the unit's summary table), and a link from any "Questions people ask" entry that is about it.
4. Vocabulary: a headword for each new idea. Panel: one sentence in the example, one clause in `key_idea`.
5. Slides: the new slides at the same place in the deck as in the notes, and the row in the summary slide. Recompile, and restore the notes layer (see "Pages with the author's notes layer").
6. Source check of the new passages only, by a fresh `sonnet` agent, with the prompt of `references/verification.md` §3. Name the statements from your own knowledge.
7. Check build, anchors, browser at 1440 px and 390 px, slide fit, screenshots of the new slides.
8. Report: what changed, the parts of the unit that still do not cover the idea (explainer, interactive, quiz), and the check results. Then add an entry to `JOURNAL.md` and update `SNAPSHOT.md`.

**Reviewing the notes.** One procedure of eight steps, in `references/notes-review.md`. Each unit has one review page, `notes_pdf/<module>-<unit>_review.html`, and each request of the author is one round on it: a review by Claude, or the transfer of the author's PDF comments. The author accepts or rejects each item, marks each answered note Reviewed, and clicks "Round complete". Claude then applies the round to the notes and to every file made from them, without asking about the scope. Do not change `notes.md` while its review page has an unresolved note: answer the notes on the page, and wait until the author has marked every note Reviewed (a resolved note is a reviewed note) (`references/notes-review.md`, "Rules").

**A term with two meanings.** If a word means different things in different texts ("normalization": standardization in data mining, min–max scaling in many libraries), say at the second meaning which one the unit uses, and link to the question-and-answer entry that explains both.

## Every claim about the data can be checked (decided 2026-12-05)

A reader must be able to check a statement about the running example without searching for the data.

1. **The claim quotes its inputs.** A statement that rests on a computation from the data gives the values it uses: "With C10 ($310,000), the other incomes go from $28,000 (C1) to $95,000 (C5), so they lie between 0 and (95 − 28)/(310 − 28) = 0.24", not "the other incomes lie between 0 and 0.24". A statement directly under the table it uses needs no more. A script recomputes each displayed computation from its printed inputs.
2. **Each module has a Data page**, generated by a script in `build/module-NN/` from the same data as the numbers scripts. It shows each running-example dataset under its own anchor: in full when small, as a summary with a sample when large. Each table says which units and sections use it. The Module 2 page is the pilot; the author approved the pattern on 2026-12-05. Copy it:
    - **File:** `content/modules/module-NN/data.md`, a regular page with `weight: 80` (like `practice.md`), not a unit folder, so the menu, the module table and the Materials page do not list it. The module page `_index.md` links to it, under the practice-quiz line. URL: `/modules/module-NN/data/`.
    - **Generated by** `build/module-NN/build_data_page.py`, which reads the numbers scripts, checks every row against the tables in the notes, and stops on any difference. Anchors name the dataset (`#twelve-customers`, `#purchases`, `#weather-stations`), with one per unit (`#unit-1`). Each dataset has a "Used in" line that links to the notes headings that use it.
    - **Links:** in the notes `{{< ref "/modules/module-NN/data" >}}#id`; in the panels root-relative `/modules/module-NN/data/#id` (`canonifyURLs` rewrites it to the sub-path); in a deck relative `../../modules/module-NN/data/#id` with `{target="_blank" rel="noopener"}` (the compiler's attr_list keeps it). A figure slide gets no link: its data is linked from the slides next to it.
    - **Checks:** `check_data_links.py` (every link resolves; deck links are relative, open a new tab and say so) and `check_displayed_claims.py` (each quoted computation recomputed from its printed inputs). Both have `--break`.
    - **Claims that rest on every row** (means, standard deviations, correlations, PCA) keep their wording and get a link, not a list of inputs.
3. **The first mention of a dataset** in each notes section, panel and data slide links to its table on the Data page. In the notes and panels the link opens in the same tab. From a slide it opens in a new tab, and the link text says so: "the 12 customers (opens in a new tab)".
    - **Explainers:** a data line under the heading of each section that uses a dataset, made by `add_datarefs` in the builder (`references/explainer.md`). It opens a new tab.
    - **Interactives:** each dataset in "The data" dialog links to its table, through `DATAPAGE` and `data: [anchor, heading]` (`references/interactive.md`, "Data page links"). It opens in the same tab.
    - **Every dataset of a page is on the Data page**, also data that only an interactive uses. `build/check_static_data_links.py` checks the explainers and interactives of every module, with no exceptions.
4. **Never a pop-up window** (`window.open`): it changes the context without warning. A native `<dialog>` is accessible, as in the interactives' "The data" dialog; the decks have none yet.
5. **Modules that share data** (Modules 3 and 4 reuse and extend C1–C24): a label means the same object on every Data page. Check each table against the earlier modules' scripts.

## The Python page and its demonstrations (decided 2026-12-06)

Each unit can have a Python page, built from one Quarto source. The page holds "Try it" demonstrations: small widgets placed right after the code that they change.

- The course notes have no demonstrations, and the interactives stay separate. The notebook gets each page demonstration as a live ipywidgets cell (2026-12-08).
- The author locked five design rules, D1 to D5: coverage, controls, placement and form, the rail, and the pilots. Read them in `references/python-page.md` before you propose, build or change a demonstration.
- The look and behavior of a new demonstration follow "Design of a Try it demonstration" in `references/python-page.md` (approved 2026-12-08; model: `docs/mockups/try-it-n-init.html`).
- Propose the list of demonstrations to the author before you build them.

## The module page (decided 2026-12-07)

The module page (`content/modules/module-NN/_index.md`) lists the units, and the lessons of each unit. Modules 2, 3 and 4 follow these rules.

1. **Every `## ` heading is a unit heading.** `layouts/modules/list.html` puts each unit, from its heading to the next one, in one box, with a thin rule above each lesson. A unit heading is 24 px, between the page title and the body text. Do not add another `## ` heading to a module page.
2. **The unit's links come first.** The line `[Unit page](…) · [Course notes](…)` follows the unit heading directly, before the first lesson, because it covers both lessons. The link text is the label itself: no bold label before it, and not the unit title, which the heading above already shows (author, 2026-12-24).
3. **Each lesson has a "Notes:" line**, right under the lesson line:

    ```markdown
    {{< lessonnotes "/modules/module-04/k-means/notes" "Choosing the initial centroids" "Bisecting K-means" >}}
    ```

    - List the notes sections that the lesson covers, in the order of the notes. Split the sections by the lesson's `topic` and the text under the lesson.
    - Leave out "The running example", "Questions people ask" and "Take it further".
    - The build fails if a title is not a heading of the notes page.
4. **Every item of a lesson card links its key term, in bold, to the notes section that explains it** (author: "If the label is important enough to state, there should be a link"). Each item names an idea, so no item is left plain. The page colors the first bold term of a list item blue, so a bold term without a link looks broken, and an item without one looks less important. If the term is not the first words of the item, bold the phrase where it stands ("How to handle **missing values**").

    ```markdown
    - **{{< noteslink "/modules/module-04/k-means/notes" "Where K-means fails" >}}The clusters:{{< /noteslink >}}** globular or …
    ```

    - The second argument is the title of any heading of that page (`##`, `###`), with a straight apostrophe. The build fails if it is not a heading.
    - A label with two ideas gets two links inside the bold: `**{{< noteslink … >}}Discretization{{< /noteslink >}} and {{< noteslink … >}}binarization{{< /noteslink >}}**`.
    - A label may link to another module's notes, for example normalization to Module 2.
    - Link to where the idea is really taught, even in another unit or module. If that differs from what the module page claims (the page lists an idea for the lesson; the notes put it in "Take it further", or another unit teaches it), add an open question for the author (below); the module page shows it in the red box too.
5. **Checks:** a check build; `python3 build/check_module_labels.py [--build scratch/checkbuild] [module-NN …]`, which checks the `<ul>` cards inside the unit boxes and fails on an item without a bold link (Modules 1, 5, 6 and 7 still fail, 2026-12-07); a link from each anchor to the built notes page.
6. **After a new layout or shortcode file**, the author's preview on port 1313 (`hugo server -M`) must be restarted, or it shows the shortcode call as text.

## Open questions for the author (decided 2026-12-07)

Put every question that is still open into `course_site/data/open_questions.yaml`, with your recommendation (`q`, `rec`), under `all` or under the page's content path (`modules/module-04/k-means/python.md`). `layouts/_partials/open-questions.html` shows them in a red box at the top of the Python page or the module page (key `modules/module-NN/_index.md`; `all` applies to Python pages only), only in `hugo server`, so students never see them. Remove an entry when the author decides it. A question asked only in a reply is easily forgotten.

## Pages with the author's notes layer

The author annotates pages with the `html-notes` skill. A page then has three marked blocks (`<!-- html-notes:…:begin -->` … `end -->`) and a `<page>.notes.js` file beside it, which holds the author's notes. Since 2026-12, many decks, explainers and interactives in `course_site/static/` have one.

- A build script or the slide compiler writes the page again without the blocks. After you regenerate such a page, run `python3 ~/.claude/skills/html-notes/scripts/add_notes.py <page>`. It restores the layer and keeps the notes file. `add_notes.py --all course_site/static --check` lists pages whose layer is out of date.
- Never edit, overwrite or delete a `.notes.js` file. Back it up before a rebuild, and confirm afterwards that it is unchanged.
- Run `add_notes.py` only on a page that already has a `<page>.notes.js`. On any other page it adds a layer and creates an empty notes file (two agents did this on the supplement interactives, 2026-12-05). Pages without a layer stay without one.
- The uncommitted layers are the author's work. Do not commit them with your change unless the author asks; do not revert them.

## Before you start a unit

1. Find the unit in `content/modules/module-NN/_index.md`: its `unit:` text, its lessons, its dates. The unit's `## ` heading on the module page must be the same text.
2. Find its sources in `course_materials/module-NN_*/` (`slides/`, `textbook/`). Read `course_materials/README.md` for the file names. Extract the deck and the textbook section with `pdftotext -layout`, and read both in full.
    - Map each lesson of the unit to its deck slides and its textbook sections. A lesson can have no deck of its own: in 2026 some topics had one lecture, and the 2027 schedule gives them two. Then find the slides for its topics in the other lesson's deck or in the chapter deck, and say so in the report.
    - The Spring 2026 unit folders (`~/src/2025/cap-f5771-s2026_hugo-zen-experiments/content/module/…`) hold Python files in `src/` of unknown origin (AI-written or the author's). Do not use them as a source for the notes. They may serve later as demos; mention them only when the author asks for demos.
3. Check open questions in the newest handoff that block the unit. Ask the author before you write text that depends on them.
4. Run `git status` in each of the three repositories. Commit an author's edit by itself first.

## The order of work, with gates

Each step ends at a gate. Do not start the next step until the gate is passed.

| # | Part | Made with | Gate |
|---|---|---|---|
| 1 | Goal, main takeaway, objectives (`unit.yaml`) | the deck first, then the textbook body | **Author approves.** Stop and ask. |
| 2 | Vocabulary (`vocabulary.yaml`) | the deck's terms; the textbook definitions | one headword per idea, used in every later part. Author approves the headwords |
| 3a | Outline of the notes: one `## ` section per main idea | the deck's order of topics | **Author approves.** |
| 3b | Course notes (`notes.md`) | the deck, then the textbook body; a script for every number | source check by a fresh `sonnet` subagent; findings confirmed and fixed |
| 3c | Rail panels (`section-NN-*.yaml`) | the notes: one panel per notes section | build clean |
| 3d | Textbook gap check (`verification.md` §3b) | a fresh agent per unit reads the whole textbook section and lists what the notes leave out, as major, medium or minor | **Author decides** what to add; add it with the script; source-check only the new passages |
| 4 | Visual explainer (`static/explainers/<unit>.html`), with interactive figures where changing the figure is the lesson (`references/explainer.md`, "Interactive figures") | `visual-explainer` skill; a build script | source check; `__verify()`; browser check of every control |
| 5 | Slides, after the explainers: in the explainer's order, with the explainer's figures exported as SVG, plus slides from the notes for definitions and procedures (`references/slides.md`) | `md_to_yaml` skill | `check_autofit.py` clean; set `materials.slides` in `unit.yaml` |
| 6 | Interactives (`static/interactives/<name>.html`) | written directly; see `references/interactive.md` | browser check at 16:9 and 390 px, served from an empty folder; axe-core 0 violations; Data page links checked |
| 6b | Second source check | a fresh `sonnet` agent: explainer, interactive text, slides, quiz (`verification.md` §3c) | findings confirmed and fixed |
| 7 | Practice quiz | a page under the site; set `materials.practice`. After the last unit: the module quiz, `module-NN/practice.md` | build clean; the link resolves |
| 8 | Module page | links to the parts above, by the rules in "The module page" below. The Materials page lists the unit by itself, from `unit.yaml` | build clean; `check_module_labels.py` clean |

After step 8: report to the author with the verification results (`references/verification.md`). Then update `JOURNAL.md` and `SNAPSHOT.md` together, and write a handoff if the session ends.

## Quick reference

| Task | Where |
|---|---|
| Unit folder files, with templates from the pilot | `references/unit-files.md` |
| Source check prompt, build checks, browser checks, report | `references/verification.md` |
| Interactive pattern (16:9 stage, modes, magnifier, list entry) | `references/interactive.md` |
| Explainer pattern | `references/explainer.md` |
| Python page, "Try it" demonstrations, rules D1–D5 and the approved design | `references/python-page.md` |
| Slides: order, figures from the explainers, compile | `references/slides.md` |
| Hugo behaviours that break templates silently | `references/hugo-gotchas.md` |
| Defects in the staged textbook, and the form the notes use | `references/textbook-defects.md` |
| Gap check prompt (textbook against notes) | `references/verification.md` §3b |
| Check build | `cd course_site && hugo --noBuildLock -d scratch/checkbuild` |
| Module page: lesson links, label links | `lessonnotes`, `noteslink` shortcodes; `python3 build/check_module_labels.py` ("The module page") |
| Python page: link to a step of an interactive | `::: {.interactive name="…" step="…"}` in the `.qmd`; `build/python/check_interactive_links.py` (`references/python-page.md`) |
| Open questions for the author | `course_site/data/open_questions.yaml` (red box on the Python page, preview only) |
| Browser preview | `hugo server -p 1314 ...` — never port 1313 (the author's preview) |
| Install the magnifier and the shortcut switch | `python3 interactives/add_lens.py <name>` (from the workspace folder) |
| Data page links of explainers and interactives | `build/data_links.py` (`add_datarefs`); check with `python3 build/check_static_data_links.py [--module module-NN] [--break]` |
| Accessibility of an interactive | `references/interactive.md`, "Accessibility"; axe-core 0 violations |
| Prose format check | `python3 ~/.claude/skills/plain-technical-english/scripts/check_prose.py <file>` |
| Notes heading map for links from an interactive | `build/notes_headings.py` (inserted at `/*__HEADINGS__*/`) |
| Check those links against a check build | `python3 build/check_notes_anchors.py` |
| Round half up in Python | `r()` and `fmt()` in `build/module-04/store_data.py` |
| Which deck has a lesson | Decks are per unit, and a unit spans two lessons. Find the lesson's unit in `module-NN/_index.md` (`lessons:`), and the deck in that unit's `unit.yaml` (`materials.slides`); the deck's subtitle names its lessons. If the author names a lesson whose deck does not have the topic, say which deck you changed. |
| Review of a unit's notes: the automated review (HTML page with checkboxes) and the author's comments (annotated PDF in `notes_pdf/`, or Marked) | `references/notes-review.md`; checklist `references/review-checklist.md`; items `references/review-items.md`; page `scripts/review_html.py`; PDF comments `scripts/pdf_comments.py` |
| A review limited to links, equation syntax and grammar, when the author asks for it | `references/notes-review.md`, section "The pass for links, equations and grammar"; symbols typed as plain text: `scripts/plain_symbols.py` |
| Restore the notes layer after a rebuild | `python3 ~/.claude/skills/html-notes/scripts/add_notes.py <page>` |

## Required skills

- **REQUIRED:** `plain-technical-english` for every text: notes, YAML text, captions, replies, commit messages.
- **US spelling** in every student-facing text (author, 2026-11-14): neighbor, neighborhood, color, behavior, center, gray, modeling. `build/us_spelling.py` converts a file set (dry run by default) and keeps `aria-labelledby`.
- `visual-explainer` (step 4), `md_to_yaml` (step 5), `playwright-cli` (browser checks), `pdf` or `pdftotext -layout` (sources).
- `hugo-course-builder` only before a change to a template or shortcode. A new unit needs no template change.
- Do **not** use `frontend-design`. Do **not** make a claude.ai Design canvas, even for `/design`.

## Common mistakes (each one happened on the pilot)

| Mistake | Rule |
|---|---|
| Notes written from the deck and memory, with only the textbook headings read | Read the textbook body. State the source of each part in the report. |
| A number worked by hand (a date difference was wrong) | Compute every number with a script in `build/module-NN/`. |
| `/design` made a claude.ai canvas, which then had to be rewritten | An interactive is one standalone HTML file. Write it directly. |
| The first explainer covered the book section by section | An explainer is an illustrated post on one question, about 10–12 minutes. |
| A page chose "link" or "planned" with `fileExists` and went stale in `hugo server` | Put `planned: true` in `data/interactives.yaml`. |
| An interactive file was written to `static/interactives/` before its list entry; the author's preview failed to start (Module 4, 2026-11-14) | Add the `data/interactives.yaml` entry first, then write the file. Keep the site buildable at every step. |
| A displayed formula gave a different result from its displayed inputs ((1.610 − 0.453)/1.610 printed as 0.718; it gives 0.719) | Recompute every displayed computation from its printed inputs with a script (`build/module-04/check_displayed_unit1.py`), and make the check fail once. |
| Playwright test browsers used the real Chrome app; the author's Dock icon then brought a headless test browser forward and Chrome showed no window | Close test browsers when a check ends (`playwright-cli close-all`). The author can start their own Chrome with `open -n -a "Google Chrome"`. |
| A fix made a nearby sentence false | Read the text around each fix. |
| A quote from the source check "not found" | `pdftotext` keeps the ligatures U+FB01 (fi) and U+FB02 (fl). Search for part of the word. |
| The author's hand edit of `calendar.yaml` was overwritten | `git status` first; edit by exact replacement. |
| A build check was trusted without a test | Make each new check fail once, then restore the files. |
| A Kumar deck linked or cited for students | The decks are not ADA compliant. Students get the `md_to_yaml` slides; the notes never send them to a deck. |
| Asked the author which textbook edition students use | Students do not use the textbook. Cite no textbook sections to them. |
| Asked the author several decisions in one message | Ask one decision at a time, and wait for the reply. |
| The slides were text and tables only, written from the notes (Modules 2–6, first Module 7 deck); the author teaches with slides, explainers and interactives together | Write the slides after the explainers, in their order, with their figures (`references/slides.md`). |
| Asked about the content of the notes (PCA depth) before the vocabulary | Follow the steps in order. A question about the notes waits for step 3a. |
| The pilot's notes had passed a source check, but left out 5 major textbook ideas (cosine as an angle, extended Jaccard, data that is not in records, …) | A source check finds wrong statements, not missing ones. Run the gap check (step 3d) on every unit. |
| One random sample "showed" that stratified sampling is better; the sample actually drawn was worse | Never argue from one random draw. Compare methods by their spread over all samples (computed, or enumerated), and say that one draw can still be far off. |
| Unit 1 called hypothetical customers C9 and C10; unit 2 used C9 and C10 for real customers with other values | A label in a running example means the same object in every unit. Give hypothetical objects no label ("another customer", "a second row for C2"). |
| Number cards put a median income next to a mean purchase amount; the author read them as a mean and a median of one quantity | Group numbers by attribute, with a label, and compare like with like. |
| The interactive showed 19.22 where the notes have 19.23 (the stored double was 19.224999…) | Round halves up in every script and page; in JavaScript add a tiny epsilon before rounding; in Python use `Decimal` with `ROUND_HALF_UP` for money. |
| `Decimal` with `ROUND_HALF_UP` still printed 1.707 for 1.7075, because the float was 1.70749999… (Module 4) | Round to 9 decimals first, then round half up: `Decimal(repr(round(x, 9)))`, as `store_data.r` and `fmt` do. Compare every script output before and after such a change. |
| A Predict or quiz question could be answered only from the answer to the question before it | Each question stands alone: it restates its setting and gives every value it needs. |
| The notes named "the textbook" to students (the Hopkins statistic) | Students never see the textbook named. Write "some texts" when a variant must be mentioned. |
| An interactive linked to the top of the notes | Link to the most specific heading, through the heading map, and run `check_notes_anchors.py`. |
| Scatter points fell outside their panels; random data did not have the correlation printed under it | Build example data to have the exact value its label states; scale each panel to its own data; look at a screenshot of every figure. |
| Text said "the book notes that…", "the book's Example 2.20" | Only one attribution line, at the top. Inside the text, state the fact plainly. |
| A slide shortened a claim of the notes: "age counts 4.2 times as much as income", where the notes say "the largest difference in age … 4.2 times … the largest difference in income" (Module 2, 2026-12-05) | A slide bullet keeps every qualifier that makes the claim true: which objects, which difference, which method. Shorten other words. |
| A claim about the data that the reader cannot check without finding the table (author, 2026-12-05) | Quote the inputs in the claim, and link the dataset to the module's Data page. |
| A link to a "Questions people ask" entry used an anchor that does not exist: the entries are bold paragraphs, not headings | Link to `#questions-people-ask` and name the entry in the text, or make the entry a heading. Check every new anchor in the check build. |
| The unit's "Unit page · Course notes" line came after lesson 1 (Modules 3–7), so lesson 2 seemed to have no links; blue card labels were not links (2026-12-07) | Put the unit line under the unit heading; give each lesson a `lessonnotes` line and each blue label a `noteslink` ("The module page"). |
| A recompiled deck lost the author's notes layer | Run `add_notes.py` on every regenerated page that had a layer. |


## Three repositories

The workspace (`erlebach/cap5771-s2027-workspace`), `course_site/` (`erlebach/cap5771-s2027`) and `course_site/figures/` (`erlebach/cap5771-s2027-figures`) are separate. Commit and push each one by itself. Commit only when the author asks.
