# Format of a review items file (`notes_pdf/<unit>_<stamp>_claude-review.json`)

The generator `~/.claude/skills/cap5771-unit-builder/scripts/review_html.py` turns this file into `notes_pdf/<unit>_<stamp>_claude-review.html`, the page that the author reads.

```json
{
  "unit": "Decision trees",
  "unit_tag": "M3U1",
  "notes_file": "course_site/content/modules/module-03/decision-trees/notes.md",
  "notes_url": "/modules/module-03/decision-trees/notes/",
  "notes_commit": "<short SHA of course_site HEAD when the items were checked>",
  "reviewed_on": "2026-12-19",
  "reviewer": "Claude (automated review)",
  "numbers_script": "build/module-03/unit1_auto_review_numbers.py",
  "items": [
    {
      "id": "M3U1-01",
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

- `id`: unit tag and a two-digit number, in line order (`M3U1-07`). It never changes once the author has seen the file. An answer to an author's PDF comment gets an id with H and the comment's number: `M3U1-H07`.
- `source`: `claude` (a finding of the automated review; the default) or `human` (Claude's answer to one of the author's PDF comments). A `human` item also has `page` (the PDF page) and `comment` (the author's comment, quoted); its `problem` holds Claude's answer.
- `kind`: 1 to 18 from the checklist (`references/review-checklist.md`); 14 is "other".
- `quote`: a verbatim substring of the current `notes.md` (the generator checks it). For an insertion, the text just before the new text.
- `action`: `replace` (the quote becomes `change`), `insert-after` (`change` is inserted after the quote's paragraph), or `question` (a question for the author; `change` holds the question, with the recommended answer first and its reason).
- `verdict`: `valid` (a careful teacher would want it fixed) or `doubtful` (arguable or minor).
- `accept_default`: Claude's suggestion, `true` (accept) for valid items, `false` (reject) for doubtful items and questions. The page starts every item undecided and colors the suggested box. The author checks Accept or Reject on each item.
- Every number in `change` comes from the numbers script.
