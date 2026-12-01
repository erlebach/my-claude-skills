# skills — Journal

Chronological log of features, bug fixes, and architectural decisions.

## 2026-07-28 12:20 — Project initialized

- Project created at `/Users/erlebach/.claude/skills`

## 2026-12-01 11:36 — html-notes: highlight workflow, Highlights panel, H key

- **Remove note** in a highlight's popup: drops the note and its conversation, keeps the highlight (and its For AI flag).
- **Last colour, as in Books:** after the first colour choice, a selection is highlighted at once in the last colour
  (localStorage `wmn-last-color`, global to local pages); its popup still offers Strike, Delete needs no dialog, and Esc deletes it
  while that popup is open. No highlight is made while notes are off.
- **Fix:** one mouseup ran the selection callback twice and the second run closed the popup; a per-mouseup token keeps only the latest.
  Root cause (likely a stale timer) not proven.
- **Step-through list:** Highlights and one entry per colour in use.
- **Highlights panel** (toolbar button or H): colour chips kept in step with the step-through list, search over the words, the note and
  its conversation, click to go to a highlight (its words flash), Copy as Markdown.
- **Decision:** H belongs to the layer like N (user's choice); on a deck, H over a note still hides it. Pages that use H (reveal.js) lose it.
- Docs: USAGE.md and SKILL.md updated; TODO 7 revised, TODO 11 (search across pages) added. Tests: test_highlights.py 153 ok.
- Open: show the context of a search match beyond the 200-character preview cut (suggested, not yet decided).
- Handoff: `/Users/erlebach/Binders_FSU/University/handoffs/HANDOFF_html-notes-highlights-panel-shipped_2026-12-01_11h36mEST.md`
