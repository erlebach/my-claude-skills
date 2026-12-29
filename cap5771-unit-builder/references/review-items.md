# Format of a review items file (`notes_pdf/<module>-<unit>_review.json`)

The generator `~/.claude/skills/cap5771-unit-builder/scripts/review_html.py` turns this file into `notes_pdf/<module>-<unit>_review.html`, the page that the author reads.

```json
{
  "unit": "Decision trees",
  "unit_tag": "M3U1",
  "notes_file": "course_site/content/modules/module-03/decision-trees/notes.md",
  "notes_url": "/modules/module-03/decision-trees/notes/",
  "rounds": [
    {"id": "R1",
     "reviewed": {"commit": "<12 digits>", "date": "<ISO date>", "branches": ["main"], "version": "<12 hex digits of SHA-256>"},
     "source": "Claude's automated review",
     "applied": {"commit": "...", "date": "...", "branches": ["main"]},
     "checks": ["<check and result>"]}
  ],
  "reviewed_on": "2026-12-19",
  "reviewer": "Claude (automated review)",
  "numbers_script": "build/module-03/unit1_auto_review_numbers.py",
  "items": [
    {
      "id": "R1M3U1-01",
      "line": 123,
      "section": "Fewer candidates",
      "anchor": "fewer-candidates",
      "kind": 4,
      "kind_name": "Imprecise or wrong statement",
      "quote": "exact text copied from the current notes.md, verbatim, one line or less",
      "problem": "What a student or teacher would trip on. Markdown.",
      "action": "replace",
      "change": "The new text, word for word, ready to paste. Markdown, with math as \\( \\) or $$ $$.",
      "also": "Derived files that must change with it, or empty.",
      "confidence": "high",
      "verdict": "valid",
      "accept_default": true,
      "runs": ["blind 12", "loo 7"]
    }
  ]
}
```

- `id`: the round, the unit tag and a number (author, 2026-12-26): `R2M2U2-70` is round 2, module 2, unit 2, item 70. The number continues through the rounds of a unit and never restarts. Items made before 2026-12-26 have no round in their id (`M3U1-07`) and keep it. A new version of an accepted item, only while its round is ongoing, ends with `-r1` (`R3M2U2-83-r1`). It never changes once the author has seen the file. An answer to an author's PDF comment gets an id with H and the comment's number: `R3M3U1-H07`.
- `source`: `claude` (a finding of the automated review; the default) or `human` (Claude's answer to one of the author's PDF comments; labeled "human" on the page, with no suggested box). A `human` item also has `page` (the PDF page) and `comment` (the author's comment, quoted); its `problem` holds Claude's answer.
- `kind`: 1 to 20 from the checklist (`references/review-checklist.md`); 14 is "other".
- `round`: the id of the item's round. Written by Claude when it adds the item.
- `quote`: a verbatim substring of `notes.md` at the reviewed commit of the item's round (the generator checks it with `git show`). For an insertion, the text just before the new text. Never cut a link or a shortcode: if the quote or the `change` holds a part of `{{< interactive … >}}text{{< /interactive >}}`, of another shortcode pair or of `[text](address)`, include all of it, from the opening tag to the closing tag. A cut link shows as raw code on the page (author, 2026-12-27; for reviews made after this date, do not change the items of earlier ones).
- `file` and `file_commit`: only for an item about a file other than `notes.md` (a panel, a practice quiz, an interactive, an explainer, slides). `file` is the path from the workspace folder, `file_commit` is the last commit of that file, and `line` is its line there. The `quote` is then checked in that file, the page labels the item "Not in the notes", and `build/apply_review_round.py` changes that file. Only `replace` is allowed.
- `action`: `replace` (the quote becomes `change`), `insert-after` (`change` is inserted after the quote's paragraph), or `question` (a question for the author; `change` holds the question, with the recommended answer first and its reason).
- `with`: the ids of the items that must be accepted or rejected together with this one, for example `["M3U1-50"]` (author, 2026-12-26). Name the partner in one item only; the link works in both directions. One choice on the page then sets the whole group. Use it for every pair that depends on each other (a question and its answer, a sentence and the example that it points to), and do not ask the author to "decide them together" in the text. All the items of a group are in the same round. Not for an `-r1` item and the item that it replaces: those two need opposite choices.
- `verdict`: `valid` (a careful teacher would want it fixed) or `doubtful` (arguable or minor).
- `accept_default`: Claude's suggestion, `true` (accept) for valid items, `false` (reject) for doubtful items and questions. The page starts every item undecided and colors the suggested box. The author checks Accept or Reject on each item.
- `applied`: set by `review_html.py --applied <site commit>`, never by hand: the site commit that put the item into `notes.md`.
- `also_changed`: the other files that changed with the item when it was applied (panels, slides, explainers, interactive, practice quiz, build sources), as paths from the workspace folder. Written by Claude before `--applied`.
- Top level `rounds`: one entry per round, made by `review_html.py --new-round` (`reviewed`, `source`) and completed by `--applied` (`applied`, `checks`). Never edit `reviewed` by hand. The page shows them as the table "Rounds".
- `change_before`: the earlier proposal of an undecided item that Claude revised after a note. A decided item is never revised; a new item `<id>-r1` replaces it.
- Every number in `change` comes from the numbers script.
