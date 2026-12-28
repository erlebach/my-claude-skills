# Review of a unit's notes

A unit's notes get two reviews, in this order (author's decision, 2026-12-19):

1. **An automated review by Claude** (section "The automated review" below). Its result is an HTML review page, `notes_pdf/<module>-<unit>_review.html`, one page per version of the notes: one item per problem, each with an "Accept" checkbox, and the author's `html-notes` layer for comments.
2. **The author's own reading.** The author reads the notes and the review page. The author's own comments come in one of two forms:
    - **An annotated PDF** in `notes_pdf/`, printed from the notes page of the site and saved as `notes_pdf/<module>-<unit>_<stamp>_human-review.pdf` (see "File names" below). Follow "The steps" below.
    - **Comments on the review page,** with the notes layer, on any item.

Claude's answers to the author's PDF comments are added to the same page, as items with `source: "human"` (author's decision, 2026-12-19). The author decides on them with the same checkboxes. No answers `.md` file is written any more: `notes.md` is the only Markdown file of a review. The answers files of the first three reviews (`*_human-review_answers.md`) and comments in Marked 3 belong to the old process.

Why both: in a trial on three units (2026-12-19, `notes_pdf/review_trial/RESULTS_2026-12-19_11h12mEST.md`), automated reviewers found about half of the author's 124 comments (48 % without examples in the checklist, 54 % with them, 60 % for two reviewers together). They also found about 27 real problems per unit that the author had not marked, with 1 wrong finding in 231, and two errors of fact. They missed most "why?" questions, statements that are correct but imprecise, word-level wording and weak examples.

The PDF procedure was used on three units (2026-12-15 to 2026-12-18): Module 2 unit 1 (49 comments), Module 2 unit 2 (68) and Module 3 unit 1 (35). The review files of these units are the models: `notes_pdf/data_types_quality_similarity_2026-12-05_13h48mEST_human-review_answers.md`, `notes_pdf/data_preprocessing_2026-12-05_13h12mEST_human-review_answers.md`, `notes_pdf/decision_trees_2026-12-05_13h12mEST_human-review_answers.md`. Read the newest one before you start.

## The automated review

Do it before the author reads the notes.

**File names** (author, 2026-12-20). Each unit has one review page for all its reviews. Its files start with `<module>-<unit>_review`, where `<module>` is the module folder and `<unit>` the unit folder, for example `module-02-data-preprocessing_review`. A unit folder name alone is not unique.

| File | What it is |
|---|---|
| `<module>-<unit>_review.json` | the rounds and the items: Claude's findings and Claude's answers to the PDF comments (`source: "human"`) |
| `<module>-<unit>_review.html` | the review page |
| `<module>-<unit>_review.decisions.js`, `<module>-<unit>_review.notes.js` | the author's choices and notes on the page |
| `<module>-<unit>_review.shown.json`, `<module>-<unit>_review.build.js` | the fingerprints of the items as shown, and the time of the last build |
| `<module>-<unit>_<stamp>_human-review.pdf` | an annotated print; `<stamp>` is the commit time of the printed version, `YYYY-MM-DD_HHhMMmEST` |

**Rounds and versions.** A round is a group of items about one version of `notes.md`: Claude's review of that version, the comments of a PDF printed from it, or both. Each round records two commits:

- **reviewed:** the commit of `notes.md` that the items quote, with its date, the branches that contain it, and its version;
- **applied:** the site commit that put the accepted items into the notes, with its date and branches.

Each item names its round (`"round": "R2"`). Its quote and line number refer to that round's version, and the generator checks each quote with `git show` at that commit. Old rounds stay on the page as the record; the page opens on the latest round. A commit hash names a version on any branch, so the rounds work when the notes are not on `main`.

**The version mark.** The site prints "Version of these notes: <12 hex digits>" under the title of every notes page: the first 12 digits of the SHA-256 of `notes.md` (`layouts/_partials/notes-version.html`). Every PDF print carries it. `review_html.py --new-round --pdf <PDF>` reads it from the PDF, finds the commit of `notes.md` with that version, and starts the round there. If no commit matches, the PDF was printed from uncommitted notes, and the script stops. So a PDF, its round and `notes.md` always match. Commit `notes.md` before a review or a print.

The author's choices and notes belong to the item ids of the page: rebuild the page only to fix its display or to add items with new ids. The generator stops if a saved decision names an item that is no longer in the items file. Commit each annotated PDF in the workspace before you apply its comments. The pages built before 2026-12-20 were renamed; the items file lists their former names in `former_stems`, and the page still reads the choices saved under those names.

The files are in the skill: the checklist with examples `references/review-checklist.md`, the items format `references/review-items.md`, and the generator `scripts/review_html.py`.

1. **Record the version.** Commit the notes in `course_site/`. Then start the round: `review_html.py --new-round <module>-<unit>_review.json`. It records the last commit of `notes.md`, and stops if the file has uncommitted changes. Line numbers in the review refer to that version.
2. **Review with a fresh agent,** not the one that wrote the notes, on the session's model. Give it:
    - the notes file, the unit's panels and vocabulary, its interactive, explainers and Python page source, the textbook PDF (`pdftotext -layout`), and the other units' notes (to propose links; exclude this unit's own folder from searches);
    - `references/review-checklist.md`, `references/review-items.md`, and the standing decisions (section "Decisions that carry over to every review" below);
    - the numbers script to write, `build/module-NN/unitK_auto_review_numbers.py`, which imports the unit's data module (`unit_numbers.py`, or `unit1_data.py` in Module 2 unit 1; look in `build/module-NN/README.md`).

    It writes `notes_pdf/<module>-<unit>_review.json`. A second reviewer, merged into the same file, raised recall by 6 points in the trial; use one when the author asks for a deeper review.
3. **Check the items** with a second fresh agent: recompute each number from the script, drop wrong items, and set `verdict` (valid or doubtful). The generator checks that every quote is verbatim in the notes.
4. **Build the page:**

    ```bash
    uv run --no-project --with markdown python ~/.claude/skills/cap5771-unit-builder/scripts/review_html.py notes_pdf/<module>-<unit>_review.json
    ```

    It writes `notes_pdf/<module>-<unit>_review.html` and adds the `html-notes` layer (it keeps an existing `<module>-<unit>_review.notes.js`). The math uses the site's local KaTeX. Open the page in a browser at 1440 px and 390 px before you give it to the author.
5. **The author decides.** Each item has an Accept box and a Reject box, which exclude each other. Every item starts undecided; Claude's suggestion (`accept_default`) colors one box, green for Accept and red for Reject (author, 2026-12-19). An accepted item will be applied. ◀ ▶ in the top bar, or the keys J and K, go through the items that the current filter shows, with "n of N" between them; the filters "Undecided", "Human", "AI" and "Accepted, not in the notes" set the scope. "Accept shown (N)" and "Clear shown (N)" act only on the items that the current filters show and on the items linked to them; N is the number of items that change, and a rejected item is never accepted this way (author, 2026-12-28). In Chrome, the author clicks "Connect folder" once and chooses the folder that holds the page (`notes_pdf/`; the page names it, and refuses another folder); every change is then saved to `notes_pdf/<module>-<unit>_review.decisions.js` (and kept in the browser's localStorage). The author comments on an item with a note.
6. **Read the decisions and the notes:**

    ```bash
    python3 ~/.claude/skills/cap5771-unit-builder/scripts/review_html.py --decisions notes_pdf/<module>-<unit>_review.json
    python3 ~/.claude/skills/html-notes/scripts/resolve_notes.py notes_pdf/<module>-<unit>_review.html list --all
    ```

    A note on an item overrides its proposal. The `--decisions` output ends with "Review complete: yes" only when every item is accepted or rejected, every note is reviewed, and the author has clicked "Round complete". Pages built before 2026-12-19 saved `true`/`false` for every item; the page and the reader keep only the values that differ from the suggestion.
7. **Apply** the accepted items, only when the page has no unresolved note (see "Rules"), then follow steps 7 to 10 of "The steps" below (derived files, record, verify, close). After the site commit, record the round:
    1. Give each applied item that changed other files an `also_changed` list in `<module>-<unit>_review.json`: the paths, from the workspace folder, of the panels, slides, explainers, interactive, practice quiz and build sources that changed with it.
    2. Run `review_html.py --applied <site commit> --check "<check and result>" … <module>-<unit>_review.json`, with one `--check` for each check of step 9 of "The steps" and its result.

    **Apply with the script, then inspect** (2026-12-24, three rounds). Run `python3 build/apply_review_round.py notes_pdf/<module>-<unit>_review <notes.md> [IDs of question items]`. It stops unless the review is complete. Apply question items and any item whose `change` is an instruction ("Delete the whole bullet") by hand, as the item says. Then check `notes.md` for these defects, which each happened once:

    - a paragraph between two table rows (the script now moves a paragraph that follows a table row after the table; check anyway);
    - a sentence that separates a colon from the table or list it introduces;
    - an `{{< answer "Derivation" >}}` block with no `{{< /answer >}}` (the real build fails: "shortcode must be closed");
    - an interactive link or other raw HTML inside an `answer` block: the block renders Markdown with raw HTML off, so Hugo drops it and warns "Raw HTML omitted". Put such a link on the section's "More practice:" line.

    A fix that moves text or follows the item's own instruction changes no wording; list it in the `--check` of the round. Any change of wording needs an item.

    **A mechanical check, or a review that the author asked for, finds a fault in the accepted text.** While the round is open, add an `-r1` item. When the author has clicked "Round complete", do not touch the page: apply the round as the author accepted it, report the fault in the chat with the proposed text, and put the correction into the next round, with the author's yes (author, 2026-12-26; this replaces the earlier rule to reopen the round). Do not push while the notes hold a known fault, unless the author says so.

    **Decisions not on disk.** The review page saves decisions with its own save button, not through the notes layer. If the author says the decisions are made but `--decisions` disagrees, compare the modification time of `<module>-<unit>_review.decisions.js` with the build time of the page, and ask the author to reload the page and save.

    Each applied item then shows "✓ in the notes (<commit>)" and its other files, and its boxes are locked. The round, with its date, commit, items and checks, goes into the table "Rounds applied to the notes" at the top of the page. Mark each note with `resolve_notes.py … mark <id> fixed|answered|declined "…"`.
8. **Never renumber items** after the author has opened the page: the decisions are keyed by `id`. To add items, give them new ids and rebuild; the notes layer and the decisions are kept.

## The steps

Do them in this order. Steps 1 to 5 change no file of the site. The author approves the proposals at step 6.

0. **Find the PDF to review.** List the comments of every PDF in `notes_pdf/`, with the script of step 1:

    ```bash
    for f in notes_pdf/*.pdf; do echo "$f: $(uv run -q --no-project --with pymupdf python ~/.claude/skills/cap5771-unit-builder/scripts/pdf_comments.py "$f" | tail -1)"; done
    ```

    A PDF to review, `<module>-<unit>_<stamp>_human-review.pdf` (or an older `<unit>_<stamp>_human-review.pdf`), has 1 or more items, and its comments are not yet items (`source: "human"`) of `<module>-<unit>_review.json`. Start its round with `review_html.py --new-round --pdf <PDF> <module>-<unit>_review.json`; this also checks that the PDF shows a committed version. Many PDFs in the folder are prints with no marks ("0 items"). If the PDF that the author names has 0 items, or no PDF is left to review, stop and tell the author. Do not review an unmarked print. If more than one PDF is left, ask the author which one is next.
1. **Read the comments.**
    - PDF: run the bundled script. It lists every mark in page order, numbered from 1, with the text under the mark and the comment. Its last line gives the count by kind, and the number of marks without a comment.

        ```bash
        uv run --no-project --with pymupdf python ~/.claude/skills/cap5771-unit-builder/scripts/pdf_comments.py "notes_pdf/<file>.pdf"
        ```

    - Marked: read the CriticMarkup in the file (`{==…==}{>>Gordon: …<<}`) and the `readingMode.highlights` of every state plist for that path. How Marked stores comments, and how to recover lost ones: `~/.claude/memory/tools/marked.md`. Read both before you change the file.
2. **Find each comment in the notes.** The PDF's name starts with `<unit>`; the unit's folder is that name with each underscore replaced by a hyphen, `course_site/content/modules/module-NN/<unit-folder>/` (or `content/supplements/` for a supplement). Search its `notes.md` for the marked text, and record the line number. The PDF shows rendered text: math, links and bold are not in Markdown form, and `pdftotext` keeps "fi" and "fl" as ligatures. If a search fails, search for a shorter part of the text.
3. **Read what the unit already has.** Before you propose a new figure, a new stage or new cards, find out whether the unit's interactive, explainer or Python page already shows it. An interactive keeps its state in the address, so a link can open one step with its options: `{{< interactive "tree_splits" "mode=explore&ds=points&step=bound&set=checker" >}}plot{{< /interactive >}}`. In Module 3 unit 1, 10 of the 35 comments asked for something that the interactive already did; the notes had never linked to its Explore steps.
4. **Check the disputed points and compute the numbers.**
    - Check each point that the author disputes against the extracted textbook text (`pdftotext -layout`). Mark text from your own knowledge as "own knowledge".
    - Compute every new number in `build/module-NN/unitK_review_numbers.py`, where NN is the module folder of the notes and K the unit's number in `module-NN/_index.md`. Reuse the data and functions of the module's `unit_numbers.py`. Example: `build/module-03/unit1_review_numbers.py`.
5. **Add the answers to the review page.** Each PDF comment becomes an item of `<module>-<unit>_review.json` with `source: "human"`, id `R<round><TAG>-H<comment number>`, `page`, `comment`, the `quote` from the notes, the answer in `problem`, and the proposed change, in plain technical English. The page labels it "human", and it starts undecided like every item. It has no colored box: Claude's answer is a proposal for the author to judge. A decision for the author is an item with `action: "question"`, the recommended answer first with its reason. Rebuild the page; the author's earlier choices and notes stay. (Before 2026-12-19, the answers went into `notes_pdf/<stem>.md` in the form below.)
6. **The author decides on the page:** checkboxes, and notes on the items. Read the choices and the notes as in step 6 of "The automated review". (Before 2026-12-19, the decisions were asked one at a time with `AskUserQuestion`.)
7. **Apply the changes,** first to `notes.md`, then to each file made from the notes:
    - the rail panels (`section-NN-*.yaml`) and `vocabulary.yaml`;
    - the slides: change the source YAML, recompile, and restore the notes layer;
    - the interactive (cards, questions, captions), the explainer and the module's Data page: change their build scripts, not the HTML, and rebuild;
    - the Python page, only if its source uses the changed text.

    Back up each `.notes.js` file before a rebuild. After it, run `add_notes.py` and confirm that the `.notes.js` files are unchanged (see "Pages with the author's notes layer" in `SKILL.md`).
8. **Record what was applied** in the `JOURNAL.md` entry: the differences from the proposals, the derived files changed, and the items still open. (Before 2026-12-19, this went into the answers file, under "What was applied (date)".)
9. **Verify** with the mechanical checks below, and nothing else (author, 2026-12-27; see "The checks must end" in "Rules"). No source check and no content review:
    - The Hugo check build, with no error and no warning.
    - `build/module-NN/check_displayed_claims.py` (and `--break` fails), `build/module-NN/check_data_links.py`, `build/check_notes_anchors.py`, `build/check_static_data_links.py`.
    - `check_autofit.py` of `md_to_yaml` if slides changed: no slide at the floor.
    - The format check of `plain-technical-english` on every changed Markdown file.
    - A browser check at 1440 px and 390 px: no KaTeX error, no sideways scroll, and no display formula wider than its box. A clipped formula does not make the page scroll, so measure each `.katex-display`. Open each new link to an interactive step and check that it shows the right step and options.
10. **Close the session:** an entry in `JOURNAL.md`, `SNAPSHOT.md` updated, a handoff, and one commit in each repository that changed. Push only when the author says so.

## The form of the review file (before 2026-12-19)

The old answers files are `notes_pdf/<stem>_human-review_answers.md`. Their per-comment form (marked text, comment, answer, proposed change, also) is now the form of a `human` item. The parts, in this order:

1. **Title:** "Answers to the comments on the course notes: <unit title>".
2. **Header list:**
    - **Source:** the PDF file, its print date, its page count, and the number of comments by kind.
    - **Notes file:** the path of `notes.md`, and the sentence "The line numbers below refer to it. This file changes nothing in the notes yet."
    - **Numbers:** the numbers script.
    - **Textbook:** the extracted section that you checked against.
    - **Interactive:** what the unit's interactive already does, if comments ask for it.
3. **One sentence on the form of the items:** "Each item gives the marked text, your comment, my answer, and the change that I propose."
4. **Summary:** a table of the item numbers by kind: rewrite, add a link, add a derivation, change a formula or a table, your wording applied as written, vocabulary, "Take it further", discussion only, your answers to "Check yourself", a mark with no comment, no change.
5. **The author's answers:** empty at first; filled at step 6.
6. **What was applied:** empty at first; filled at step 8.
7. **Decisions that I need from you:** "I will ask these one at a time." For each decision: the items it covers, the recommendation, its reason, and what the other choice costs.
8. **One section for each PDF page** (`## Page N`), with one subsection for each item (`### N. "<marked text>"`). Join comments on the same point into one item ("### 3 and 4. …"). Each item has these lines:
    - **Marked (line L):** the text of `notes.md` under the mark.
    - **Comment:** the author's comment, shortened if long, with its meaning kept.
    - **Answer:** your answer. Say plainly when the author is right, and when the notes are right, with the source.
    - **Proposed change (lines L1 to L2):** the new text, word for word, as a block quote, ready to paste.
    - **Also:** the derived files that must change with it, with their paths.

## Kinds of item and what to do

| Kind | What to do |
|---|---|
| A mark with no comment (a highlight, a stamp) | Give your reading of the mark, and ask the author to confirm it. |
| The author's answer to a "Check yourself" question | Compare it with the notes' answer. Usually no change. |
| The author's own wording | Apply it as written, unless it is wrong; then say why. |
| A request for a derivation | Put the derivation in a closed block: `{{< answer "Derivation" >}}…{{< /answer >}}`. Compute each number in the review script. |
| A request for a figure, a stage or a plot | First look for it in the interactive and the explainer (step 3). Propose a direct link. Propose new work only if nothing shows it. |
| A mention of another unit or module | Add a link to the section there. Use `ref`, never an absolute address, so that the link works on the author's laptop and on the site. |
| A change that applies to every unit | Mark it "(all units)", and ask about it as a separate decision. |
| A topic outside the course | Say where it is taught, or move it to "Take it further". |

## Rules

- **One request, one round** (author, 2026-12-24). Every request of the author that adds items to the review file starts a new round: Claude's review of `notes.md`, Claude's review of a PDF, or the transfer of the author's PDF annotations. Start it with `review_html.py --new-round [--pdf <PDF>] --request "<the request, in a few words>"`. If one request asks for a PDF transfer and an automated review, they are two rounds (author, 2026-12-24): the transfer round first, then the automated review as the next round, once the transfer round is closed. Two PDF transfers in a row, with different annotations, are also one round: while the round that the first transfer started is open, `--new-round --pdf` adds the next PDF to it, if the PDF shows the version that the round reviews. Items that Claude adds while answering the author's notes on the page (`<id>-r1` items, new items) stay in the open round: they are replies, not a new request. A new request is refused until the current round is closed: every item decided, every note Reviewed, and the accepted items applied with `--applied`. `--new-round` enforces all three. A transfer round and an automated review are never mixed (author, 2026-12-24): while a transfer round is open, an automated review is refused, also when the author asks for it; close the transfer round first, then start the automated review as the next round. Only a second PDF transfer joins an open transfer round.
- **Only the review page changes `notes.md`** (author, 2026-12-20). A change goes into `notes.md` only as an accepted item of `<module>-<unit>_review.html`. This holds for comments on a PDF print, for notes and for requests in the chat. Each becomes an item on the page first. The only exception is an explicit instruction of the author to change `notes.md` directly.
- **The author closes a round with the button "Round complete"** (author, 2026-12-27; it replaces the rule of 2026-12-26, which took a round as complete when nothing was undecided). The button works when every item is decided and every note is answered and Reviewed. When only the click is missing, a green bar at the top of the page asks for it (author, 2026-12-28). The click is saved in `.decisions.js`, which Claude never writes. `review_html.py --decisions` prints the state of the round.
    - **Open** (no click, even if everything is decided): Claude answers notes, revises undecided items, and adds `-r1` items for accepted ones. Claude adds other new findings only with the author's yes in the chat.
    - **Complete** (clicked): Claude applies the round and adds nothing to it. The build stops if its items change. A later finding goes into the next round, which starts when the author asks for a review (full or partial) or a PDF transfer, or says yes to Claude's suggestions in the chat. The new item names the item that it corrects.
    - **Reopen round** takes the click back until the round is applied. Claude never asks for this only to add its own findings.
    - If only the click is missing, tell the author, with the full path of the page. Rounds applied before 2026-12-27 need no click.
- **The checks must end** (author, 2026-12-27). Each source check of new text found small faults, which led to another round, without an end.
    1. **Applying a round runs the mechanical checks only** (step 9 of "The steps"). Claude proposes no new items.
    2. **A content review happens only when the author asks for one.** One request gives one review and one list of findings.
    3. **Corrections from a review are not reviewed again.** Claude computes their numbers before the author sees them. The author's decision is the last check.
    4. **At most two runs of the mechanical checks.** Run them, fix the form of what fails in one pass, and run them once more. If a check still fails, or if a fix for one rule breaks another rule, stop and report both rules to the author. Do not fix again: two rules that conflict (for example, British spelling and US spelling) would give an endless sequence of corrections.
- **A decision is never changed by Claude** (author, 2026-12-20). Items are only appended: new items get new ids and start undecided, and the decisions and the text of the decided items stay as they are. `review_html.py` keeps the fingerprint of every item as shown in `<module>-<unit>_review.shown.json`, and it stops if the text of a decided item has changed since the author saw it. To propose a new version of a decided item, add an item `<id>-r1` that says which item it replaces.
- **A round is closed once it is applied** (author, 2026-12-20). After `--applied`, no item of the round can change: the page locks the boxes of every item of the round, the rejected ones too. A new round (`--new-round`) starts only when the latest round is closed: every item accepted or rejected, every note Reviewed, and every accepted item applied (see "One request, one round"). The author's notes on the page (`html-notes`) are the conversation with Claude about the items, so they count like the decisions.
- **Claude makes the three commits of a round itself, without asking** (author, 2026-12-20). This is an exception to "commit only when the author asks", for these three commits only:
    1. the site commit of `notes.md` before a round starts;
    2. the site commit of `notes.md` and the files made from it, after the checks pass (the applied commit);
    3. the workspace commit of the round's record: the review files, `.decisions.js`, `.notes.js`, the numbers script and build sources, then `JOURNAL.md` and `SNAPSHOT.md` in a last commit of their own.

    Follow the rules of the `git` skill: stage exact paths (never `git add .` or `-u`), a conventional-commit subject written from the diff, `JOURNAL.md` last with its newest heading as the subject, and the `Co-Authored-By` trailer. Do not stage the author's other files, such as notes files of other pages. Push only when the author says so.
- **The two site commits are checked, not assumed.** `--new-round` stops if `notes.md` has uncommitted changes, so the reviewed version is always a commit. `--applied <commit>` stops if `notes.md` has uncommitted changes or differs from that commit, so the applied commit always holds the result.
- **Applied items are marked** (author, 2026-12-20). After the accepted items are in `notes.md` and the site is committed, run `review_html.py --applied <site commit> <module>-<unit>_review.json`. Only a complete review is marked. The page shows "✓ in the notes (<commit>)" on each applied item and locks its boxes, and its filter "Accepted, not in the notes" lists what is left. Commit `<module>-<unit>_review.shown.json` and `<module>-<unit>_review.build.js` with the page. `build.js` holds the time of the last build: an open page that is older shows a red bar that asks the author to reload it.
- **`notes.md` is not changed while its review page has unresolved notes** (author, 2026-12-19). This holds for `notes.md` and for every file made from it. A resolved note is a reviewed note: the author has marked it **Reviewed** on the page. Claude's mark (`fixed`, `answered` or `declined`) does not resolve a note, although the `html-notes` layer calls such a note "resolved". A note that is open, queued **For AI**, or answered by Claude but not yet reviewed is unresolved. A reply from the author opens the note again. The author has something to review only where the card shows a **Reviewed** button (author, 2026-12-26). One exception: an empty highlight whose paragraph changed shows the button but does not count (author, 2026-12-26). Before you change `notes.md` for a review, list the unresolved notes:

    ```bash
    python3 ~/.claude/skills/cap5771-unit-builder/scripts/review_html.py --decisions notes_pdf/<module>-<unit>_review.json
    ```

    The lines "Notes for the author to review" and "Notes for Claude to answer" are the list. The command also prints the undecided items and the notes that the page lists as unattached (it opens the page in headless Chromium). **Name every unattached note to the author by its number** when you ask for Reviewed marks: an unattached note is not next to its item. The step-through lists of the page include unattached notes, after the others.

    `build/apply_review_round.py` runs the same check first, and stops without changing `notes.md` unless it prints "Review complete: yes" (author, 2026-12-24: overfitting R1 was applied while notes #1 and #6 were not Reviewed, and #6 was unattached). Never change `notes.md` for a review in any other way, and never mark a round applied to work around this check. The review is complete, and `notes.md` can change, only when every item is accepted or rejected and every note is reviewed. If the list is not empty, do not change `notes.md`. Answer the notes on the review page instead:
    1. If the item is still undecided, revise its `change` in `<module>-<unit>_review.json`. Keep the item's `id`, put the old proposal in `change_before`, and end `problem` with "(Proposal revised after your note #N.)". If the author has already accepted or rejected it, do not change it (see the next rule). Add a new item `<id>-r1` instead, which says which item it replaces.
    2. Compute each new number in the review numbers script.
    3. Rebuild the page with `review_html.py`. Back up `<module>-<unit>_review.notes.js` first, and confirm afterwards that the file has not changed.
    4. Mark each note with `resolve_notes.py … mark`: `fixed` when the proposal changed, `answered` when it did not.
    5. Stop, and wait for the author.

    A note whose paragraph was rewritten can show under "unattached". Tell the author its number.
- **Edit only the files that the author names,** and the files made from them. The review file is yours until the author comments in it. After that, do not append to it or change it unless the author asks. An edit to a file that is open in Marked starts a new, empty Marked state, and the comments seem to disappear (2026-12-16).
- **Read every comment before you answer any.** Comments on page 12 often answer a question asked on page 3.
- **Change nothing in the site before the author's answers.** An answer from the author can change several proposals.
- **The scope question is always asked,** even when it seems clear: the notes only, or the notes and every file made from them. The answer for all three units so far was "every file made from them".
- **Keep open items open.** A change that the author decides for one unit can also fit the other units, for example the first sentence of "Take it further" (2026-12-18). Apply it to each other unit during that unit's own review. List it in the handoff.

## Decisions that carry over to every review

The author made these decisions in the first three reviews (2026-12-14 to 2026-12-18). Apply them in every later review, and to new notes, without asking again. Propose a change to one only if a comment asks for it, and then say which decision it changes. The rules for the form of the notes (links to the goal, objectives and vocabulary panels, the "More practice:" line, derivation blocks, the first sentence of "Take it further") are in `references/unit-files.md`, section "Course notes".

| Decision | Rule |
|---|---|
| Scope | Apply each change to the notes and to every file made from them: panels, vocabulary, slides, interactive, explainers, the module's Data page, and the Python page if its source uses the changed text. Ask the scope question with this as the recommended option. |
| Marks with no comment | Give your reading. The author confirms it or corrects it. |
| More detail for the instructor | When a comment asks for more detail than students need, write it in `instructor_notes/module-NN_unit-K.md` (in the workspace, not published), with the numbers from the review script. |
| More flash cards | When a comment asks for more practice on a topic, add cards to the unit's interactive, at least 5 per topic, and a topic filter `#mode=cards&group=…` that the "More practice:" line can open. |
| A request for a figure or a stage | Link to the step of the interactive or the figure of the explainer that already shows it. If nothing shows it, prefer a worked example in the notes to a new interactive stage. Do not add figures to the Data page. |
| Another module or unit | Every mention links to its section there, with `ref`, so that the link works on the author's laptop and on the site. |
| A dataset from an earlier unit | Say only what this unit adds (new attributes, new rows), and link to the earlier table. Do not tell the history of the dataset. |
| A topic no unit teaches | Do not name it in a list of methods ("a set of rules" was removed). If it must stay, put it in "Take it further". |
| "Sample" | A sample is a set of data objects, as in the textbook. Say once in each unit that uses it that scikit-learn calls one data object "a sample". |
| A term with two meanings | Keep the term, say which meaning the unit uses, and link to the question that explains both. |
| The class label of the store customers | "Returned in March" in every module. A narrow table can shorten its header to "Returned" if the text next to the table gives the full name. |
| Regression and classification | Regression predicts a quantity, not "a number": a digit used as a name is a class. |
| Money in intervals | Interval ends are in thousands of dollars: \( (122, 216] \), with "in $1,000". Amounts outside intervals keep their commas: 122,000. |
| Math after a colon | A thin space (U+2009), not a normal space (rule in `course_site/CLAUDE.md`). |
| Every figure is cited (author, 2026-12-24) | Each mention of a figure, plot, dendrogram or curve links to the interactive step (with its options in the address) or the explainer figure that draws it. Check in a browser that the link opens that step. In the text, tell the reader to press N, not →, to go to the next stage: on the author's copies the notes layer takes the arrow keys. |
| Numbers up to ten (author, 2026-12-24) | In prose, write zero to ten as words ("three clusters", "the SSE is zero"). Keep digits in math, formulas, tables, worked calculations, values with units and labels (C3, step 22, Predict question 5). |
| Class names (author, 2026-12-25) | In prose, write a class name in backquotes: "the five `no` customers", "class `yes`". Math and table cells stay as they are. |
| Links to the explainers (author, 2026-12-24, M4U2-01) | One line after the unit-page line of the notes: "Two visual explainers show the same examples as figures: [title](/explainers/<file>.html) for …". Add it to a unit when its round is applied. |
| The three writing rules, all units (author, 2026-12-26, M3U1-55) | Class names in backquotes, numbers up to ten as words, and the explainer line apply to every unit of the course, finished units too, and to the files made from the notes. |
| Short notation in a narrow column | Join its parts with non-breaking spaces (U+00A0), as in "(1, 4) → no" (after the comma, and on both sides of the arrow), so that it never wraps. |

## Decisions for one unit only

These were decided for one unit. Do not apply them elsewhere without asking.

- **Module 2 unit 1:** ratings map to 0 to n − 1, as in the textbook; the notes say once that subtracting 1 does not change \( |x - y| \).
- **Module 3 unit 1:** the leaf notation "(1, 4) → no", with the header "Leaves: (yes, no) → predicted class"; the gain \( \Delta = I(\text{parent}) - I(\text{children}) \ge 0 \); the worked example of C12 with a missing income in training.

## Display problems that the reviews found

- A space that stands alone between two inline elements was lost in top-level lists (Zen lays them out as table rows). Fixed site-wide by a CSS rule in `custom.css` (2026-12-15).
- After a colon, inline math follows a thin space (U+2009), not a normal space (rule in `course_site/CLAUDE.md`).
- A short notation in a narrow table column, such as "(1, 4) → no", needs non-breaking spaces, or it wraps.
- A long display formula inside a list item is clipped, even at 1440 px. Split it into two formulas.
