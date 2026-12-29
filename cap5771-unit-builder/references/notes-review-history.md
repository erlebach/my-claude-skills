# History of the notes review (do not follow)

The current process is in `references/notes-review.md`. This file keeps the rules that were replaced, the trial, and the form of the old answers files, so that old files can still be read.

## Rules that were replaced

| Old rule | Replaced by |
|---|---|
| One review page per version of the notes | One page per unit, with all its rounds (author, 2026-12-20) |
| Two reviews in a fixed order: Claude's, then the author's (author, 2026-12-19) | Each request is a round; a transfer round comes before a review round if the author asks for both (author, 2026-12-24) |
| Claude does not add to the review file after the author has commented in it | In an open round, Claude answers notes and adds `-r1` items (author, 2026-12-27) |
| A round is complete when nothing is undecided (2026-12-26) | The author clicks "Round complete" (author, 2026-12-27) |
| The scope question is always asked: the notes only, or every file made from them | Always every file, without asking (author, 2026-12-28) |
| One commit in each repository at the end | Three fixed commits for each round (author, 2026-12-20) |
| Decisions asked one at a time with `AskUserQuestion`; answers and "What was applied" in an answers `.md` file | Decisions on the review page; the record is in `JOURNAL.md` and in the table of rounds (2026-12-19) |

## Old files

- The answers files of the first three reviews (`*_human-review_answers.md`) and comments in Marked 3 belong to the old process.
- An edit to a file that is open in Marked starts a new, empty Marked state, and the comments seem to disappear (2026-12-16).

- The pages built before 2026-12-20 were renamed; the items file lists their former names in `former_stems`, and the page still reads the choices saved under those names.
- Pages built before 2026-12-19 saved `true`/`false` for every item; the page and the reader keep only the values that differ from the suggestion.

## The trial

Why both: in a trial on three units (2026-12-19, `notes_pdf/review_trial/RESULTS_2026-12-19_11h12mEST.md`), automated reviewers found about half of the author's 124 comments (48 % without examples in the checklist, 54 % with them, 60 % for two reviewers together). They also found about 27 real problems per unit that the author had not marked, with 1 wrong finding in 231, and two errors of fact. They missed most "why?" questions, statements that are correct but imprecise, word-level wording and weak examples.

The PDF procedure was used on three units (2026-12-15 to 2026-12-18): Module 2 unit 1 (49 comments), Module 2 unit 2 (68) and Module 3 unit 1 (35). Their answers files: `notes_pdf/data_types_quality_similarity_2026-12-05_13h48mEST_human-review_answers.md`, `notes_pdf/data_preprocessing_2026-12-05_13h12mEST_human-review_answers.md`, `notes_pdf/decision_trees_2026-12-05_13h12mEST_human-review_answers.md`.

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
