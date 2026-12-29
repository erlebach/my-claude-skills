#!/usr/bin/env python3
"""Build the HTML review page of a unit's notes from its items file, or read the author's decisions.

Build:      uv run --no-project --with markdown python review_html.py notes_pdf/<unit>_<stamp>_claude-review.json
New round:  python3 review_html.py --new-round [--pdf <annotated PDF>] [--request "<the author's request>"] notes_pdf/<module>-<unit>_review.json
            (one request of the author that adds items = one round, except that a second PDF transfer
            while the transfer round is open joins it; otherwise refused while the latest round is
            undecided, has an unreviewed note, or has accepted items not yet applied. Records the reviewed
            version: the one printed on the PDF, or the last commit of notes.md)
Decisions:  python3 review_html.py --decisions notes_pdf/<unit>_<stamp>_claude-review.json
Applied:    python3 review_html.py --applied <site commit> [--check "<check and result>" ...] notes_pdf/<unit>_<stamp>_claude-review.json
            (marks every accepted item not yet marked as being in notes.md at that commit, adds a round with
            the checks to the log at the top of the page, and rebuilds. Before it, write each item's
            "also_changed": the other files that changed with it.)

The page is notes_pdf/<unit>_<stamp>_claude-review.html. Each item has an "Accept" and a "Reject" box;
both start unchecked, and Claude's suggestion colors one of them (green: accept, red: reject). In Chrome,
the author connects the folder once; every change is then written to
notes_pdf/<unit>_<stamp>_claude-review.decisions.js. The browser also keeps a copy in localStorage.
The button "Round complete" closes the latest round: the click is saved in the decisions file
("complete"), and only then can the round be applied. After it, the build refuses new items in that round.
The build adds the html-notes layer (comments in <unit>_<stamp>_claude-review.notes.js) and keeps
an existing notes file. Format of the items file: notes_pdf/review_items_schema.md.
"""
import hashlib
import html
import json
import re
import subprocess
import sys
from pathlib import Path

ADD_NOTES = Path.home() / ".claude/skills/html-notes/scripts/add_notes.py"
KINDS = {1: "Unclear reference", 2: "Mention without a link", 3: "Number without its derivation",
         4: "Imprecise or wrong statement", 5: "Missing explanation", 6: "Question that does not stand alone",
         7: "Topic that no unit teaches", 8: "Existing material not linked", 9: "Dataset hard to follow",
         10: "Notation, formatting and display", 11: "Practice", 12: "Take it further",
         13: "Plain technical English", 14: "Other",
         15: "Why? not answered", 16: "Correct but imprecise", 17: "Weak example", 18: "Term used before it is defined",
         19: "Grammar", 20: "Equation syntax and symbols"}
MATH = re.compile(r"(\$\$.+?\$\$|\\\[.+?\\\]|\\\(.+?\\\))", re.S)


PREVIEW = "http://localhost:1313"  # the author's Hugo preview


def site_links(text, notes_url=None):
    """Turn the site's link forms into addresses of the author's preview, so that a link in an
    item opens: {{< ref "/path" >}}, {{< interactive "name" "state" >}}text{{< /interactive >}},
    and a link to a heading of the notes, (#anchor)."""
    text = re.sub(r'\{\{<\s*ref\s+"([^"]+)"\s*>\}\}', lambda m: PREVIEW + m.group(1).rstrip("/") + "/", text)

    def inter(m):
        href = f"{PREVIEW}/interactives/{m.group(1)}.html" + (f"#{m.group(2)}" if m.group(2) else "")
        return f'<a href="{html.escape(href)}">{m.group(3)} ↗</a>'
    text = re.sub(r'\{\{<\s*interactive\s+"([^"]+)"(?:\s+"([^"]*)")?\s*>\}\}(.*?)\{\{<\s*/interactive\s*>\}\}',
                  inter, text, flags=re.S)
    text = re.sub(r"\]\(/(?=[a-z])", f"]({PREVIEW}/", text)      # a root-relative link, such as /explainers/x.html
    if notes_url:
        text = re.sub(r"\]\(#", f"]({PREVIEW}{notes_url}#", text)
    return text


def md(text, notes_url=None):
    """Markdown to HTML, with math kept for KaTeX (rendered in the browser). Links open the
    author's preview in a new tab."""
    import markdown
    if not text:
        return ""
    text = site_links(text, notes_url)
    keep = []

    def stash(m):
        tex = m.group(0)
        display = tex.startswith("$$") or tex.startswith("\\[")
        body = tex[2:-2]
        keep.append(f'<span class="m{" d" if display else ""}" data-tex="{html.escape(body, quote=True)}">'
                    f'{html.escape(tex)}</span>')
        return f"\x00{len(keep) - 1}\x00"

    out = markdown.markdown(MATH.sub(stash, text), extensions=["tables", "sane_lists"])
    out = re.sub(r'<a href="(http[^"]*)">', r'<a href="\1" target="_blank" rel="noopener">', out)
    return re.sub(r"\x00(\d+)\x00", lambda m: keep[int(m.group(1))], out)


def git(top, *a):
    return subprocess.run(["git", "-C", str(top), *a], capture_output=True, text=True, check=True).stdout


def notes_repo(data, root):
    """(repository top, path of notes.md in it) for the unit's notes."""
    nf = (root / data["notes_file"]).resolve()
    top = Path(git(nf.parent, "rev-parse", "--show-toplevel").strip()).resolve()
    return top, nf.relative_to(top).as_posix()


def file_text(root, path, commit):
    """The text of a file (path from the workspace folder) at a commit of the repository that holds it."""
    f = (root / path).resolve()
    top = Path(git(f.parent, "rev-parse", "--show-toplevel").strip()).resolve()
    return git(top, "show", f"{commit}:{f.relative_to(top).as_posix()}")


def version(text):
    """The version of a notes file: the first 12 hex digits of its SHA-256. The site prints it under
    the title of the notes page (layouts/_partials/notes-version.html), so it is on every PDF."""
    return hashlib.sha256(text.encode()).hexdigest()[:12]


def commit_info(top, commit):
    """Commit hash (12 digits), commit date, and the branches that contain the commit."""
    h, date = git(top, "log", "-1", "--format=%H %cI", commit).split()
    branches = git(top, "branch", "--contains", h, "--format=%(refname:short)").split()
    return {"commit": h[:12], "date": date, "branches": branches}


def round_of(data, it):
    return it.get("round", data["rounds"][0]["id"] if data.get("rounds") else None)


def link_groups(data):
    """Items that one choice decides together: id -> the other ids of its group. An item names its partners
    in "with"; the link works in both directions, and through a chain."""
    by = {it["id"]: it for it in data["items"]}
    group = {}
    for it in data["items"]:
        for o in it.get("with", []):
            if o not in by or o == it["id"]:
                sys.exit(f"{it['id']}: \"with\" names {o}, which is not another item of this file.")
            if round_of(data, by[o]) != round_of(data, it):
                sys.exit(f"{it['id']}: \"with\" names {o}, an item of another round.")
            joined = group.get(it["id"], {it["id"]}) | group.get(o, {o})
            for i in joined:
                group[i] = joined
    return {i: [x for x in by if x in g and x != i] for i, g in group.items()}


def load(json_path):
    data = json.loads(Path(json_path).read_text())
    root = Path(json_path).resolve().parent.parent
    top, rel = notes_repo(data, root)
    # each item quotes the notes version of its round
    texts, bad = {}, []
    for it in data["items"]:
        r = next(r for r in data["rounds"] if r["id"] == round_of(data, it))
        if it.get("file"):    # an item about another file quotes that file at its own commit
            if it["quote"] not in file_text(root, it["file"], it["file_commit"]):
                bad.append(f"{it['id']} ({it['file']}, {it['file_commit']})")
            continue
        c = r["reviewed"]["commit"]
        if c not in texts:
            texts[c] = git(top, "show", f"{c}:{rel}")
            if version(texts[c]) != r["reviewed"]["version"]:
                sys.exit(f"Round {r['id']}: notes.md at {c} has version {version(texts[c])}, not {r['reviewed']['version']}.")
        if it["quote"] not in texts[c]:
            bad.append(f"{it['id']} ({r['id']}, {c})")
    ids = [it["id"] for it in data["items"]]
    dup = sorted({i for i in ids if ids.count(i) > 1})
    if bad or dup:
        sys.exit(f"Quote not found in {data['notes_file']} at its round's version: {bad}; duplicate ids: {dup}")
    return data, root


def item_html(it, notes_url):
    kind = it.get("kind_name") or KINDS.get(it.get("kind"), "Other")
    action = it.get("action", "replace")
    label = {"replace": "Proposed change", "insert-after": "Proposed addition (after this paragraph)",
             "question": "Question for you"}[action]
    link = f'http://localhost:1313{notes_url}#{it.get("anchor", "")}'
    also = f'<div class="also"><b>Also:</b> {md(it["also"], notes_url)}</div>' if it.get("also") else ""
    runs = ", ".join(it.get("runs", []))
    human = it.get("source") == "human"
    dis = " disabled" if it.get("applied") or it.get("_closed") else ""
    changed = (f'<div class="changed"><b>Also changed with it:</b> '
               + ", ".join(f"<code>{html.escape(f)}</code>" for f in it["also_changed"]) + "</div>"
               if it.get("also_changed") else "")
    applied = (f'<span class="badge applied">✓ in the notes ({html.escape(str(it["applied"]))})</span>'
               if it.get("applied") else "")
    linked = it.get("_with", [])
    linkline = (f'<div class="linked"><b>Linked with</b> '
                + ", ".join(f'<a href="#{o}">{o}</a>' for o in linked)
                + ": one choice accepts, rejects or clears them together.</div>" if linked else "")
    loc = (f'Line {it.get("line", "?")} · <a href="{link}" target="_blank" rel="noopener">{html.escape(it.get("section", ""))} ↗</a>')
    show = lambda s: md(s, notes_url)
    if it.get("file"):
        loc = f'<b>Not in the notes:</b> <code>{html.escape(it["file"])}</code>, line {it.get("line", "?")}'
        applied = applied.replace("✓ in the notes", "✓ applied")
        if it["file"].endswith((".js", ".html", ".py")):    # source code: show it as it is
            show = lambda s: f"<p><code>{html.escape(s)}</code></p>"
    yours = (f'<div class="yours"><b>Your comment (PDF page {it.get("page", "?")}):</b> {md(it.get("comment", ""), notes_url)}</div>'
             if human else "")
    return f"""
<section class="item {it.get('verdict', 'valid')} {action}{' human' if human else ''}{' applied' if it.get('applied') or it.get('_closed') else ''}" id="{it['id']}" data-id="{it['id']}" data-round="{html.escape(str(it.get('round', '')))}" data-kind="{it.get('kind', 14)}" data-default="{str(bool(it.get('accept_default'))).lower()}" data-with="{' '.join(linked)}">
  <div class="ihead">
    <label class="acc{' sugg' if it.get('accept_default') and not human else ''}"><input type="checkbox" class="accept" aria-describedby="{it['id']}-t"{dis}> Accept</label>
    <label class="rej{' sugg' if not it.get('accept_default') and not human else ''}"><input type="checkbox" class="reject" aria-describedby="{it['id']}-t"{dis}> Reject</label>
    <span class="iid" id="{it['id']}-t">{it['id']}</span>{'<span class="badge human">human</span>' if human else ''}{applied}
    <span class="kind">{it.get('kind', '')}. {html.escape(kind)}</span>
    <span class="badge {it.get('verdict', 'valid')}">{it.get('verdict', 'valid')}</span>
    <span class="conf">confidence: {it.get('confidence', '')}</span>
  </div>
  <div class="loc">{loc}{f' <span class="runs">({html.escape(runs)})</span>' if runs else ''}</div>
  {linkline}
  {yours}
  <div class="now"><b>Now:</b><blockquote>{show(it['quote'])}</blockquote></div>
  <div class="problem"><b>{'My answer' if human else 'Problem'}:</b> {md(it.get('problem', ''), notes_url)}</div>
  <div class="change"><b>{label}:</b> {show(it.get('change', ''))}</div>
  {also}
  {changed}
</section>"""


CSS = """
:root { --nobg:#fde8e6; --no:#a3261b; --ink:#1d2430; --dim:#5b6575; --line:#d9dee6; --ok:#1f7a4d; --okbg:#e7f5ee; --warn:#8a5a00; --warnbg:#fff4dc; --q:#3b4fa8; --qbg:#eaeefc; }
* { box-sizing: border-box; }
/* Georgia draws the digit 0 like a small letter o; take the digits from Times New Roman (author, 2026-12-25) */
@font-face { font-family: "Review digits"; src: local("Times New Roman"), local("TimesNewRomanPSMT"); unicode-range: U+0030-0039; }
@font-face { font-family: "Review digits"; font-weight: 700; src: local("Times New Roman Bold"), local("TimesNewRomanPS-BoldMT"); unicode-range: U+0030-0039; }
body { font: 17px/1.55 "Review digits", Georgia, "Times New Roman", serif; color: var(--ink); margin: 0; background: #fafbfc; }
main { max-width: 860px; margin: 0 auto; padding: 1rem 1.2rem 6rem; }
h1 { font: 600 1.6rem/1.25 system-ui, sans-serif; margin: 1.2rem 0 .4rem; }
h2 { font: 600 1.15rem/1.3 system-ui, sans-serif; margin: 2rem 0 .6rem; padding-top: .4rem; border-top: 1px solid var(--line); }
.meta { color: var(--dim); font-size: .95rem; }
.meta li { margin: .15rem 0; }
#bar { position: sticky; top: 0; z-index: 5; background: #fff; border-bottom: 1px solid var(--line); font: 14px/1.4 system-ui, sans-serif; }
#bar .in { max-width: 860px; margin: 0 auto; padding: .5rem 1.2rem; display: flex; flex-wrap: wrap; gap: .5rem; align-items: center; }
#bar button, #bar select { font: inherit; padding: .25rem .6rem; border: 1px solid #b8c0cc; border-radius: 6px; background: #fff; cursor: pointer; }
#bar button:disabled { opacity: .45; cursor: default; }
#bar #complete { font-weight: 600; border-color: #1b7a43; color: #1b7a43; } #bar #complete:disabled { border-color: #b8c0cc; color: inherit; }
#roundstate.on { color: #1b7a43; } #roundstate.off { color: #6a4b00; }
#bar button[aria-pressed="true"] { background: #1d2430; color: #fff; border-color: #1d2430; }
#count { font-weight: 600; margin-right: .5rem; }
#kind { max-width: 12rem; }
#sync { margin-left: auto; }
#sync.off { color: #a3261b; } #sync.on { color: var(--ok); }
.item { background: #fff; border: 1px solid var(--line); border-left: 5px solid var(--ok); border-radius: 8px; padding: .7rem 1rem .5rem; margin: .9rem 0; }
.item.doubtful { border-left-color: #c28a00; }
.item.question { border-left-color: var(--q); }
.item.rejected { opacity: .62; }
/* Chrome draws the menu itself only with base-select; without it, the system menu ignores the dimmed color */
@supports (appearance: base-select) {
  #kind, #kind::picker(select) { appearance: base-select; }
  #kind::picker(select) { max-height: 80vh; overflow-y: auto; }
}
#kind option.decided { color: #7a828f; }
.item.undecided { border-style: dashed; border-left-style: solid; }
.item.flash { outline: 3px solid #f0b400; outline-offset: 2px; }
#todo { font-weight: 600; } #todo.done { color: var(--ok); }
.ihead { display: flex; flex-wrap: wrap; gap: .6rem; align-items: center; font: 14px/1.4 system-ui, sans-serif; }
.acc, .rej { font-weight: 600; display: inline-flex; gap: .35rem; align-items: center; padding: .15rem .55rem; border-radius: 6px; background: #f1f2f4; cursor: pointer; }
.acc.sugg { background: var(--okbg); color: var(--ok); }
.rej.sugg { background: var(--nobg); color: var(--no); }
.acc input, .rej input { width: 1.1rem; height: 1.1rem; cursor: pointer; }
.iid { font-weight: 700; }
.kind { color: var(--dim); }
.badge { padding: 0 .45rem; border-radius: 10px; font-size: 12px; }
.badge.valid { background: var(--okbg); color: var(--ok); }
.badge.doubtful { background: var(--warnbg); color: var(--warn); }
.badge.human { background: var(--qbg); color: var(--q); }
.badge.applied { background: #1f7a4d; color: #fff; }
.changed { font-size: .93rem; color: var(--dim); overflow-wrap: anywhere; }
.roundbox { margin: 1.4rem 0; padding: .5rem 0; border-top: 1px solid var(--line); border-bottom: 1px solid var(--line); }
.roundbox summary { font: 600 1.15rem/1.3 system-ui, sans-serif; cursor: pointer; }
.roundbox summary span { font-weight: 400; font-size: .95rem; color: var(--dim); }
.rounds { font: 14px/1.4 system-ui, sans-serif; margin: .6rem 0 1rem; }
.rounds td, .rounds th { vertical-align: top; text-align: left; }
.rounds ul { margin: 0; padding-left: 1.1rem; }
#stale { display: none; background: #a3261b; color: #fff; padding: .4rem 1.2rem; font: 600 14px/1.4 system-ui, sans-serif; }
#stale.on { display: block; }
#ready { display: none; background: #1b7a43; color: #fff; padding: .5rem 1.2rem; font: 600 15px/1.4 system-ui, sans-serif; text-align: center; }
#ready.on { display: block; }
#bar #ready button { margin-left: .6rem; background: #fff; color: #14572f; border-color: #fff; font-weight: 700; }
.item.applied .acc, .item.applied .rej, .item.applied input { cursor: default; }
.yours { background: var(--qbg); border-radius: 6px; padding: .35rem .7rem; margin: .4rem 0; }
.linked { background: var(--qbg); color: var(--q); border-radius: 6px; padding: .25rem .7rem; margin: .4rem 0; font: 14px/1.4 system-ui, sans-serif; }
.conf, .runs { color: var(--dim); font-size: 13px; }
.loc { font: 13px/1.4 system-ui, sans-serif; color: var(--dim); margin: .35rem 0 .2rem; }
.now blockquote { margin: .2rem 0 .4rem; padding: .3rem .8rem; border-left: 3px solid var(--line); background: #f5f6f8; }
.now blockquote p, .problem p, .change p, .also p { margin: .2rem 0 .4rem; }
.change { background: var(--okbg); border-radius: 6px; padding: .35rem .7rem; margin: .4rem 0; }
.item.doubtful .change { background: var(--warnbg); }
.item.question .change { background: var(--qbg); }
.also { font-size: .93rem; color: var(--dim); }
table { border-collapse: collapse; display: block; overflow-x: auto; font-size: .92rem; }
th, td { border: 1px solid var(--line); padding: .2rem .5rem; }
.m.d { display: block; overflow-x: auto; margin: .3rem 0; }
.hidden { display: none; }
.item p, .item li, .item blockquote, .item td { overflow-wrap: anywhere; }
.item .katex { overflow-wrap: normal; }
.meta li, .meta code { overflow-wrap: anywhere; }
.m { position: relative; } /* contains KaTeX's hidden MathML copy */
@media (max-width: 700px) { body { font-size: 16px; } main { padding: .6rem .7rem 6rem; } }
"""

JS = r"""
(() => {
  const STEM = document.body.dataset.stem, KEY = 'review-decisions:' + STEM;
  const items = [...document.querySelectorAll('.item')];
  const acc = Object.fromEntries(items.map(it => [it.dataset.id, it.querySelector('.accept')]));
  const rej = Object.fromEntries(items.map(it => [it.dataset.id, it.querySelector('.reject')]));
  // math
  if (window.katex) document.querySelectorAll('.m').forEach(e => {
    try { katex.render(e.dataset.tex, e, {displayMode: e.classList.contains('d'), throwOnError: false}); } catch (err) {}
  });
  // state: every item undecided, then the decisions file, then a newer localStorage copy.
  // A decision is 'accept' or 'reject'; an item without one is undecided. Older pages saved
  // true/false for every item: a value equal to the suggestion was never a choice, so it is dropped.
  // complete: the author's click on "Round complete" {round, at, items}; it counts only for the latest round, with the same items
  let state = {updated: null, decisions: {}, complete: null};
  const ROUND = document.body.dataset.last, CLOSED = document.body.dataset.lastApplied === '1';
  const roundIds = items.filter(it => it.dataset.round === ROUND).map(it => it.dataset.id);
  let saved = false;   // true when the decisions file on disk holds the state of this page
  const isComplete = () => !!state.complete && !CLOSED && state.complete.round === ROUND && [...state.complete.items].sort().join() === [...roundIds].sort().join();
  const fixed = new Set(items.filter(it => acc[it.dataset.id].disabled).map(it => it.dataset.id));   // items of closed rounds
  const upgrade = d => { const out = {};
    for (const [id, v] of Object.entries(d || {})) {
      if (v === 'accept' || v === 'reject') out[id] = v;
      else if (typeof v === 'boolean') { const it = items.find(x => x.dataset.id === id);
        if (it && v !== (it.dataset.default === 'true')) out[id] = v ? 'accept' : 'reject'; } }
    return out; };
  const file = window.REVIEW_DECISIONS && [STEM, ...(document.body.dataset.former || '').split(' ')].includes(window.REVIEW_DECISIONS.page) ? window.REVIEW_DECISIONS : null;
  // a page that was renamed keeps the choices saved under its former names
  const FORMER = (document.body.dataset.former || '').split(' ').filter(Boolean);
  let local = null; try { local = JSON.parse(localStorage.getItem(KEY) || 'null');
    for (const f of FORMER) if (!local) local = JSON.parse(localStorage.getItem('review-decisions:' + f) || 'null'); } catch (e) {}
  for (const src of [file, local].filter(Boolean).sort((a, b) => (a.updated || '').localeCompare(b.updated || '')))
    state.decisions = upgrade(src.decisions), state.updated = src.updated, state.complete = src.complete || null, saved = src === file;
  const paint = () => {
    let a = 0, r = 0;
    items.forEach(it => { const d = state.decisions[it.dataset.id];
      acc[it.dataset.id].disabled = rej[it.dataset.id].disabled = fixed.has(it.dataset.id) || isComplete();
      acc[it.dataset.id].checked = d === 'accept'; rej[it.dataset.id].checked = d === 'reject';
      it.classList.toggle('rejected', d === 'reject'); it.classList.toggle('undecided', !d);
      if (d === 'accept') a++; if (d === 'reject') r++; });
    const u = items.length - a - r;
    const ap = items.filter(it => it.classList.contains('applied')).length;
    document.getElementById('count').textContent = `${a} accepted, ${r} rejected, ${ap} in the notes`;
    const todo = document.getElementById('todo');
    todo.textContent = u ? `${u} undecided` : 'All items decided'; todo.classList.toggle('done', !u);
    paintRound(); applyFilter();
  };
  // ---- "Round complete": enabled when every item is decided and every note is answered and Reviewed (author, 2026-12-27)
  let noteState = {review: [], answer: []}, dir = null;
  const NOTESKEY = 'wmn-pending:' + location.pathname;
  async function readNotes() {   // the newest of: the notes loaded with the page, the unsaved copy of the notes layer, the file on disk
    const all = [window.NOTES];
    try { all.push(JSON.parse(localStorage.getItem(NOTESKEY) || 'null')); } catch (e) {}
    try { if (dir && (await dir.queryPermission({mode: 'readwrite'})) === 'granted') {
      const t = await (await (await dir.getFileHandle(STEM + '.notes.js')).getFile()).text(); all.push(JSON.parse(t.slice(t.indexOf('{'), t.lastIndexOf('}') + 1))); } } catch (e) {}
    const d = all.filter(x => x && Array.isArray(x.notes)).sort((a, b) => (a.updated || '').localeCompare(b.updated || '')).pop();
    const N = d ? d.notes : [], txt = n => (n.text || '').trim();
    noteState = {review: N.filter(n => (n.status && !n.reviewed) || (n.was && (txt(n) || n.status))).map(n => n.num),   // as to_review() and to_answer()
                 answer: N.filter(n => n.ai || (txt(n) && !n.status)).map(n => n.num)};
  }
  const left = () => { const u = roundIds.filter(id => !state.decisions[id]).length, o = [], num = a => a.map(x => '#' + x).join(', ');
    if (u) o.push(`${u} undecided`);
    if (noteState.review.length) o.push(`to mark Reviewed: ${num(noteState.review)}`);
    if (noteState.answer.length) o.push(`Claude must answer: ${num(noteState.answer)}`);
    return o; };
  function paintRound() {
    const b = document.getElementById('complete'), t = document.getElementById('roundstate'), o = left(), c = isComplete();
    document.body.classList.toggle('complete', c);
    // the green bar: only the click is missing (author, 2026-12-28: the button alone is easy to miss)
    const ready = !CLOSED && !c && !o.length, rt = ready ? 'Everything is decided and reviewed. One click is left, so that Claude can apply the round:' : '';
    document.getElementById('ready').classList.toggle('on', ready);
    if (document.getElementById('readytext').textContent !== rt) document.getElementById('readytext').textContent = rt;
    b.classList.toggle('hidden', CLOSED); b.textContent = c ? 'Reopen round' : 'Round complete'; b.disabled = !c && o.length > 0;
    b.title = c ? `Round ${ROUND} is complete: nothing can be added to it. Reopen it to change a choice or to let Claude add items.`
      : o.length ? `Round ${ROUND} is not ready: ${o.join('; ')}.` : `Close round ${ROUND}: Claude can then apply it, and adds nothing more to it.`;
    const uns = c && !saved;   // the click is not on disk, so Claude cannot see it
    t.textContent = uns ? `${ROUND} complete in this browser only, NOT SAVED: click "Connect folder"` : CLOSED ? `${ROUND}: in the notes` : c ? `✓ ${ROUND} complete` + (o.length ? ', but ' + o.join('; ') : '') : `${ROUND} open: ` + (o.length ? o.join('; ') : 'ready to complete');
    t.className = CLOSED || (c && !o.length && !uns) ? 'on' : 'off';
    paintBulk();
  }
  // "Accept shown" and "Clear shown": only the items that the filters show, and the items linked to them (author, 2026-12-28).
  // The number is how many items the click changes. A rejected item is never accepted this way.
  const bulk = accept => { const ids = new Set();
    items.filter(it => !it.classList.contains('hidden') && !fixed.has(it.dataset.id) && accept === !state.decisions[it.dataset.id])
      .forEach(it => group(it.dataset.id).forEach(i => { if (!fixed.has(i) && accept === !state.decisions[i]) ids.add(i); }));
    return [...ids]; };
  function paintBulk() {
    for (const [id, word, accept] of [['all', 'Accept', true], ['clear', 'Clear', false]]) {
      const b = document.getElementById(id), n = bulk(accept).length;
      b.textContent = `${word} shown (${n})`; b.disabled = isComplete() || !n;
      b.title = accept ? `Accept the ${n} undecided items that the filters show, with the items linked to them. Rejected items stay rejected.`
        : `Clear the choice of the ${n} decided items that the filters show, with the items linked to them.`; }
  }
  const watchNotes = () => readNotes().then(paintRound);
  document.getElementById('complete').addEventListener('click', async () => {
    if (isComplete()) { if (!confirm(`Reopen round ${ROUND}? Claude can then add items to it again.`)) return; state.complete = null; }
    else { await readNotes(); if (left().length) { paintRound(); return; }
      state.complete = {round: ROUND, at: new Date().toISOString(), items: roundIds}; }
    paint(); write(true); });
  document.getElementById('readybtn').addEventListener('click', () => document.getElementById('complete').click());
  setInterval(watchNotes, 2000);
  // step through the items that the current filter shows (J next, K previous)
  let cur = -1, moved = false;
  for (const ev of ['wheel', 'touchmove']) addEventListener(ev, () => moved = true, {passive: true});
  addEventListener('keydown', e => { if ([' ', 'PageUp', 'PageDown', 'Home', 'End', 'ArrowUp', 'ArrowDown'].includes(e.key)) moved = true; });
  const shown = () => items.filter(it => !it.classList.contains('hidden'));
  const showPos = () => { const n = shown().length;
    document.getElementById('pos').textContent = cur >= 0 && cur < n ? `${cur + 1} of ${n}` : `– of ${n}`; };
  function step(dir) {
    const list = shown();
    if (!list.length) return;
    // the sticky bar wraps to 1-3 rows: measure it, and put each item just below it
    const off = document.getElementById('bar').getBoundingClientRect().height + 12;
    const y = window.scrollY + off;
    const tops = list.map(it => it.getBoundingClientRect().top + window.scrollY);
    let k;
    // step from the item shown last, unless the reader has scrolled away from it; then from the scroll position
    if (cur >= 0 && cur < list.length && (!moved || (r => r.top >= off - 20 && r.top < innerHeight - 40)(list[cur].getBoundingClientRect()))) k = cur + dir;
    else k = dir > 0 ? tops.findIndex(t => t > y + 5) : tops.map((t, i) => [t, i]).filter(([t]) => t < y - 5).map(([, i]) => i).pop();
    if (k === -1 || k === undefined || k >= list.length) k = dir > 0 ? 0 : list.length - 1;
    if (k < 0) k = list.length - 1;
    const it = list[k]; cur = k; moved = false; showPos();
    // the first item of a section: show its heading too
    const h = it.previousElementSibling, head = h && h.tagName === 'H2' && !h.classList.contains('hidden') ? h : null;
    const top = head ? head.getBoundingClientRect().top + window.scrollY : tops[k];
    window.scrollTo({top: top - off, behavior: 'smooth'});
    it.classList.add('flash'); setTimeout(() => it.classList.remove('flash'), 1200);
  }
  document.getElementById('prev').addEventListener('click', () => step(-1));
  document.getElementById('next').addEventListener('click', () => step(1));
  document.addEventListener('keydown', e => {
    if (e.metaKey || e.ctrlKey || e.altKey || e.isComposing) return;
    const t = e.target; if (t.closest && t.closest('input, textarea, select, [contenteditable=""], [contenteditable="true"]')) return;
    if (e.key === 'j' || e.key === 'J') { step(1); e.preventDefault(); }
    else if (e.key === 'k' || e.key === 'K') { step(-1); e.preventDefault(); }
  });
  // filters
  let filter = 'all', kind = '', round = document.getElementById('round').value;
  // the menu of kinds: (items / undecided) in the selected round; a kind with nothing undecided is dimmed (author, 2026-12-28)
  function paintKinds() {
    const inRound = items.filter(it => !round || it.dataset.round === round);
    document.querySelectorAll('#kind option').forEach(o => {
      const its = inRound.filter(it => !o.value || it.dataset.kind === o.value), u = its.filter(it => !state.decisions[it.dataset.id]).length;
      o.textContent = `${o.dataset.label} (${its.length}/${u})`; o.classList.toggle('decided', !u); o.hidden = !its.length && o.value !== kind; });
  }
  function applyFilter() {
    paintKinds();
    items.forEach(it => { const on = state.decisions[it.dataset.id];
      const show = (filter === 'all' || (filter === 'acc' && on === 'accept') || (filter === 'rej' && on === 'reject') || (filter === 'und' && !on) || (filter === 'toapply' && on === 'accept' && !it.classList.contains('applied')) ||
                    (filter === 'q' && it.classList.contains('question')) || (filter === 'human' && it.classList.contains('human')) || (filter === 'ai' && !it.classList.contains('human')) || (filter === 'doubt' && it.classList.contains('doubtful')))
                   && (!kind || it.dataset.kind === kind) && (!round || it.dataset.round === round);
      it.classList.toggle('hidden', !show); });
    cur = -1; if (document.getElementById('pos')) showPos();
    document.querySelectorAll('h2[data-sec]').forEach(h => {
      let any = false;   // only the items under this heading: several sections have the same name ("Check yourself")
      for (let e = h.nextElementSibling; e && !e.matches('h2'); e = e.nextElementSibling) any = any || (e.matches('.item') && !e.classList.contains('hidden'));
      h.classList.toggle('hidden', !any); });
    paintBulk();
  }
  document.querySelectorAll('[data-filter]').forEach(b => b.addEventListener('click', () => {
    filter = b.dataset.filter; document.querySelectorAll('[data-filter]').forEach(x => x.setAttribute('aria-pressed', x === b)); applyFilter(); }));
  document.getElementById('kind').addEventListener('change', e => { kind = e.target.value; applyFilter(); });
  document.getElementById('round').addEventListener('change', e => { round = e.target.value; applyFilter(); });
  // saving
  const syncEl = document.getElementById('sync');
  // the folder to connect is the folder that holds this page
  const FOLDER = decodeURIComponent(location.pathname.replace(/\/[^/]*$/, '')) || '.';
  const FNAME = FOLDER.split('/').pop();
  const ASK = `click "Connect folder" and choose the folder ${FNAME} (${FOLDER}), which holds this page`;
  document.getElementById('connect').title = `Choose the folder ${FOLDER}, which holds this page. Every change is then saved to ${STEM}.decisions.js there.`;
  document.querySelectorAll('.folder').forEach(e => e.textContent = FOLDER);
  // one connection for the whole folder: the handle is shared by every page here and by the notes layer (its database 'wmn')
  const DIRKEY = 'dir:' + location.pathname.replace(/[^/]*$/, '');
  const idb = name => new Promise((ok, no) => { const r = indexedDB.open(name, 1);
    r.onupgradeneeded = () => r.result.createObjectStore('h'); r.onsuccess = () => ok(r.result); r.onerror = () => no(r.error); });
  const idbGet = async (k, name) => { const db = await idb(name); return new Promise(ok => { const q = db.transaction('h').objectStore('h').get(k); q.onsuccess = () => ok(q.result); q.onerror = () => ok(null); }); };
  const idbPut = async (k, v) => { const db = await idb('wmn'); db.transaction('h', 'readwrite').objectStore('h').put(v, k); };
  const say = (t, ok) => { syncEl.textContent = t; syncEl.className = ok ? 'on' : 'off'; };
  // the shared handle, then one saved by an older version of this page
  const stored = async () => { let h = await idbGet(DIRKEY, 'wmn');
    for (const k of [STEM, ...FORMER]) if (!h) h = await idbGet(k, 'review-decisions'); return h; };
  // write runs after a click, so the browser may ask for the permission again; pick: also open the folder picker
  async function write(pick) {
    state.updated = new Date().toISOString();
    localStorage.setItem(KEY, JSON.stringify(state));
    saved = false; paintRound();
    if (!dir) dir = await stored() || null;
    if (!dir && pick && window.showDirectoryPicker) { document.getElementById('connect').click(); return; }
    if (!dir) { say(window.showDirectoryPicker ? 'Not saved to file: ' + ASK : 'Saved in this browser only (use Chrome to save to file)', false); return; }
    try {
      if ((await dir.queryPermission({mode: 'readwrite'})) !== 'granted' && (await dir.requestPermission({mode: 'readwrite'})) !== 'granted') { say('Not saved to file: ' + ASK, false); return; }
      const fh = await dir.getFileHandle(STEM + '.decisions.js', {create: true}); const w = await fh.createWritable();
      await w.write('window.REVIEW_DECISIONS = ' + JSON.stringify({page: STEM, updated: state.updated, complete: state.complete, decisions: state.decisions}, null, 1) + ';\n');
      await w.close(); say('✓ Saved to ' + STEM + '.decisions.js', true); saved = true; paintRound();
    } catch (e) { say('Not saved: ' + e.message, false); }
  }
  document.getElementById('connect').addEventListener('click', async () => {
    try { const d = dir || await window.showDirectoryPicker({mode: 'readwrite'});
      if (dir) await dir.requestPermission({mode: 'readwrite'});
      try { await d.getFileHandle(STEM + '.html'); }
      catch (e) { say(`Wrong folder: "${d.name}" does not hold this page. Choose ${FNAME} (${FOLDER}).`, false); return; }
      dir = d; await idbPut(DIRKEY, dir); write(); } catch (e) { say('Folder not connected: ' + ASK, false); }
  });
  document.getElementById('copy').addEventListener('click', () => {
    navigator.clipboard.writeText(JSON.stringify({page: STEM, updated: state.updated, complete: state.complete, decisions: state.decisions}, null, 1));
    say('Decisions copied to the clipboard', true); });
  for (const [id, accept] of [['all', true], ['clear', false]]) document.getElementById(id).addEventListener('click', () => {
    const ids = bulk(accept), n = ids.length, s = n === 1 ? '' : 's';
    if (!n || isComplete() || !confirm(accept ? `Accept ${n} undecided item${s}? Rejected items stay rejected.` : `Clear the choice of ${n} item${s}?`)) return;
    ids.forEach(i => { if (accept) state.decisions[i] = 'accept'; else delete state.decisions[i]; }); paint(); write(); });
  // Accept and Reject exclude each other; a click on the checked box clears the item
  // linked items (data-with) get the same choice; an item already in the notes never changes
  const group = id => [id, ...(items.find(it => it.dataset.id === id).dataset.with || '').split(' ').filter(Boolean)]
    .filter(i => !items.find(it => it.dataset.id === i).classList.contains('applied'));
  const choose = (id, v, on) => { if (isComplete()) return; for (const i of group(id)) { if (on) state.decisions[i] = v; else delete state.decisions[i]; } paint(); write(); };
  items.forEach(it => { const id = it.dataset.id;
    acc[id].addEventListener('change', e => choose(id, 'accept', e.target.checked));
    rej[id].addEventListener('change', e => choose(id, 'reject', e.target.checked)); });
  if (!window.showDirectoryPicker) document.getElementById('connect').classList.add('hidden');
  stored().then(async h => { if (h) { dir = h; const p = await h.queryPermission({mode: 'readwrite'});
      say(p === 'granted' ? '✓ Folder connected' : 'Not saved to file: ' + ASK, p === 'granted'); }
    else say(file ? 'Loaded ' + STEM + '.decisions.js' : 'Not saved to file yet', !!file); });
  // a rebuilt page writes <stem>.build.js; load it again when the tab gets focus, and compare
  const checkBuild = () => { const sc = document.createElement('script');
    sc.src = STEM + '.build.js?t=' + Date.now();
    sc.onload = () => { const latest = window.REVIEW_BUILD_LATEST;
      document.getElementById('stale').classList.toggle('on', !!latest && latest !== document.body.dataset.build); sc.remove(); };
    sc.onerror = () => sc.remove(); document.head.appendChild(sc); };
  addEventListener('focus', checkBuild); document.addEventListener('visibilitychange', () => { if (!document.hidden) checkBuild(); });
  setInterval(checkBuild, 30000);
  paint(); watchNotes();
})();
"""


def read_decisions(jp, items):
    """The author's decisions, id -> 'accept' | 'reject'. Pages before 2026-12-19 saved true/false for
    every item; a value equal to the suggestion was not a choice and is dropped."""
    f = jp.with_name(jp.stem + ".decisions.js")
    if not f.exists():
        return None
    raw = json.loads(re.sub(r"^window\.REVIEW_DECISIONS\s*=\s*|;\s*$", "", f.read_text().strip()))["decisions"]
    default = {it["id"]: bool(it.get("accept_default")) for it in items}
    out = {}
    for k, v in raw.items():
        if isinstance(v, bool):
            v = None if k in default and v == default[k] else ("accept" if v else "reject")
        if v in ("accept", "reject"):
            out[k] = v
    return out


def last_round(jp, data):
    """(round, its item ids, state) of the latest round. State: "applied"; "complete" (the author clicked "Round
    complete" on the page, and the round still has the same items); or "open"."""
    r = data["rounds"][-1]
    ids = [it["id"] for it in data["items"] if round_of(data, it) == r["id"]]
    if r.get("applied"):
        return r, ids, "applied"
    f = jp.with_name(jp.stem + ".decisions.js")
    c = None
    if f.exists():
        c = json.loads(re.sub(r"^window\.REVIEW_DECISIONS\s*=\s*|;\s*$", "", f.read_text().strip())).get("complete")
    if c and c["round"] == r["id"]:
        if sorted(c["items"]) != sorted(ids):
            sys.exit(f"Round {r['id']} is complete (the author clicked at {c['at']}), but its items changed: "
                     f"{sorted(set(c['items']) ^ set(ids))}. Restore them. New items go into the next round, or the author "
                     "clicks \"Reopen round\" on the page first.")
        return r, ids, "complete"
    return r, ids, "open"


def fingerprint(it):
    """What the author decided on: the item as shown, without the 'applied' mark."""
    keep = {k: it.get(k) for k in ("quote", "action", "change", "also", "problem", "comment")}
    return hashlib.sha256(json.dumps(keep, sort_keys=True, ensure_ascii=False).encode()).hexdigest()[:16]


def build(json_path):
    data, root = load(json_path)
    jp = Path(json_path).resolve()
    stem = jp.stem  # <unit>_<stamp>_claude-review
    dec = read_decisions(jp, data["items"]) or {}
    ids = {it["id"] for it in data["items"]}
    lost = sorted(set(dec) - ids)
    if lost:
        sys.exit(f"{stem}.decisions.js has decisions for items not in {jp.name}: {lost}. "
                 "Item ids of a round must not change; a new review of a new version gets a new stamp (<unit>_<new stamp>_claude-review.json).")
    last_round(jp, data)    # stops if items were added to a round that the author has completed
    # A decided item is frozen: the text that the author accepted or rejected must not change.
    # <stem>.shown.json keeps the fingerprint of every item as last built.
    shown_f = jp.with_name(stem + ".shown.json")
    shown = json.loads(shown_f.read_text()) if shown_f.exists() else {}
    changed = [it["id"] for it in data["items"] if it["id"] in dec and it["id"] in shown and shown[it["id"]] != fingerprint(it)]
    if changed:
        sys.exit(f"Items already decided by the author were changed: {changed}. Restore them. To propose "
                 "a new version, add a new item (id <old id>-r1) that says which item it replaces.")
    shown_f.write_text(json.dumps({it["id"]: fingerprint(it) for it in data["items"]}, indent=1) + "\n")
    out = jp.with_suffix(".html")
    built = subprocess.run(["date", "+%Y-%m-%d %H:%M:%S %Z"], capture_output=True, text=True,
                           env={"TZ": "America/New_York"}).stdout.strip()
    jp.with_name(stem + ".build.js").write_text(f"window.REVIEW_BUILD_LATEST = {json.dumps(built)};\n")
    def where(v):
        return (f"<code>{html.escape(v['commit'][:7])}</code>, {html.escape(v['date'][:16].replace('T', ' '))}, "
                f"branch {html.escape(', '.join(v.get('branches', [])) or '?')}")
    rows = []
    for r in data["rounds"]:
        its = [it["id"] for it in data["items"] if round_of(data, it) == r["id"]]
        rv, ap = r["reviewed"], r.get("applied")
        checks = "".join(f"<li>{html.escape(c)}</li>" for c in r.get("checks", []))
        rows.append(f"<tr><td><b>{html.escape(r['id'])}</b></td>"
                    f"<td>{where(rv)}<br>version <code>{html.escape(rv['version'])}</code><br>{html.escape(r.get('source', ''))}</td>"
                    f"<td>{where(ap) if ap else 'not yet'}</td>"
                    f"<td>{len(its)}: {html.escape(', '.join(its))}</td><td><ul>{checks}</ul></td></tr>")
    state = ", ".join(f"{html.escape(r['id'])} {'in the notes' if r.get('applied') else 'open'}" for r in data["rounds"])
    # closed at first: the table can be long (author, 2026-12-28)
    rounds_html = (f"<details class=\"roundbox\"><summary>Rounds <span>({state})</span></summary><table class=\"rounds\"><tr><th>Round</th><th>Reviewed version of notes.md</th>"
                   "<th>Applied in</th><th>Items</th><th>Checks</th></tr>" + "".join(rows) + "</table></details>")
    last = data["rounds"][-1]["id"]
    round_opts = "".join(f'<option value="{html.escape(r["id"])}"{" selected" if r["id"] == last else ""}>'
                         f'Round {html.escape(r["id"])} ({html.escape(r["reviewed"]["commit"][:7])})</option>' for r in data["rounds"])
    katex = Path("../course_site/static/katex")  # relative to notes_pdf/
    items = data["items"]
    n_valid = sum(it.get("verdict") == "valid" and it.get("action") != "question" for it in items)
    n_doubt = sum(it.get("verdict") == "doubtful" and it.get("action") != "question" for it in items)
    n_q = sum(it.get("action") == "question" for it in items)
    kinds = sorted({it.get("kind", 14) for it in items})
    kind_opts = "".join(f'<option value="{k}" data-label="{k}. {KINDS.get(k, "Other")}">{k}. {KINDS.get(k, "Other")}</option>' for k in kinds)
    body, sec = [], None
    closed = {r["id"] for r in data["rounds"] if r.get("applied")}
    links = link_groups(data)
    for it in items:
        it["_with"] = links.get(it["id"], [])
        it["_closed"] = round_of(data, it) in closed
        if it.get("section") != sec:
            sec = it.get("section")
            body.append(f'<h2 data-sec="{html.escape(sec or "")}">{html.escape(sec or "")}</h2>')
        body.append(item_html(it, data["notes_url"]).replace('<section class="item', f'<section data-sec="{html.escape(sec or "", quote=True)}" class="item', 1))
    title = f"Review of the course notes: {data['unit']}"
    page = f"""<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{html.escape(title)}</title>
<link rel="stylesheet" href="{katex}/katex.min.css">
<script src="{katex}/katex.min.js"></script>
<script src="{stem}.decisions.js" onerror="void 0"></script>
<style>{CSS}</style></head>
<body data-stem="{stem}" data-last="{html.escape(last)}" data-last-applied="{1 if data['rounds'][-1].get('applied') else 0}" data-build="{built}" data-former="{html.escape(' '.join(data.get('former_stems', [])))}">
<div id="stale" role="alert">This page was rebuilt after you opened it. Reload it (Cmd+R) to see the new version; your choices and notes are kept.</div>
<div id="bar"><div id="ready" role="status"><span id="readytext"></span><button id="readybtn">Round complete</button></div><div class="in">
  <span id="todo" aria-live="polite"></span>
  <button id="prev" title="Previous item in this view (K)" aria-label="Previous item in this view">◀</button>
  <span id="pos" aria-live="polite"></span>
  <button id="next" title="Next item in this view (J)" aria-label="Next item in this view">▶</button>
  <span id="count"></span>
  <button id="complete" disabled>Round complete</button>
  <span id="roundstate" aria-live="polite"></span>
  <button id="all">Accept shown</button>
  <button id="clear">Clear shown</button>
  <button data-filter="all" aria-pressed="true">All</button>
  <button data-filter="und" aria-pressed="false">Undecided</button>
  <button data-filter="acc" aria-pressed="false">Accepted</button>
  <button data-filter="rej" aria-pressed="false">Rejected</button>
  <button data-filter="doubt" aria-pressed="false">Doubtful</button>
  <button data-filter="q" aria-pressed="false">Questions</button>
  <button data-filter="toapply" aria-pressed="false">Accepted, not in the notes</button>
  <button data-filter="human" aria-pressed="false">Human</button>
  <button data-filter="ai" aria-pressed="false">AI</button>
  <select id="round" aria-label="Round">{round_opts}<option value="">All rounds</option></select>
  <select id="kind" aria-label="Kind of problem" title="(items / undecided) in the selected round. A dimmed kind has nothing left to decide."><option value="" data-label="All kinds">All kinds</option>{kind_opts}</select>
  <button id="connect">Connect folder</button>
  <button id="copy">Copy decisions</button>
  <span id="sync" aria-live="polite"></span>
</div></div>
<main>
<h1>{html.escape(title)}</h1>
<ul class="meta">
  <li><b>Notes:</b> <code>{html.escape(data['notes_file'])}</code>. Each item quotes the version of its round (table "Rounds"); its line number refers to that version. The page opens on the latest round.</li>
  <li><b>Reviewer:</b> {html.escape(data.get('reviewer', ''))}, {html.escape(data.get('reviewed_on', ''))}. Numbers: <code>{html.escape(data.get('numbers_script', ''))}</code>.</li>
  <li><b>Items:</b> {len(items)}: {n_valid} valid, {n_doubt} doubtful, {n_q} question{'' if n_q == 1 else 's'}.</li>
  <li><b>Page built:</b> {built}. If this page is rebuilt while it is open, a red bar asks you to reload it.</li>
  <li><b>How to use:</b> check Accept or Reject on every item. An accepted item will be applied. A choice on an item marked "Linked with" also sets the items that it names. Every item starts undecided; the colored box is Claude's suggestion (green: accept, red: reject). ◀ ▶, or the keys J and K, go through the items that the current filter shows. When every item is accepted or rejected and every note that shows a Reviewed button is marked Reviewed, click <b>Round complete</b>: Claude can then apply the round, and adds nothing more to it. Until the round is applied, <b>Reopen round</b> takes the click back. To change a proposal or answer a question, add a note to the item (hover, then the gold +). In Chrome, click "Connect folder" once and choose the folder that holds this page, <code class="folder">notes_pdf</code>: every change is then saved to <code>{stem}.decisions.js</code> there. The section links open your preview on port 1313.</li>
</ul>
{rounds_html}
{''.join(body)}
</main>
<script>{JS}</script>
</body></html>
"""
    out.write_text(page)
    print(f"wrote {out} ({len(items)} items)")
    r = subprocess.run([sys.executable, str(ADD_NOTES), str(out)], capture_output=True, text=True)
    print((r.stdout + r.stderr).strip().splitlines()[-1] if (r.stdout + r.stderr).strip() else "add_notes: no output")


PLAYWRIGHT_PY = "/opt/miniconda3/bin/python"
_ORPHANS = r"""
import json, sys
from pathlib import Path
from playwright.sync_api import sync_playwright
with sync_playwright() as pw:
    b = pw.chromium.launch(); p = b.new_page()
    p.goto(Path(sys.argv[1]).resolve().as_uri()); p.wait_for_timeout(800)
    btn = p.locator(".wmn-bar button", has_text="unattached")
    ids = []
    if btn.count() and btn.first.is_visible():
        btn.first.click()
        ids = p.evaluate("() => [...document.querySelectorAll('.wmn-panel:not(.wmn-hpanel) .wmn-card')].map(c => c.dataset.id)")
    print(json.dumps(ids)); b.close()
"""


def unattached_notes(page, notes):
    """Numbers of the notes that the page lists as "unattached", read from the page itself in headless Chromium,
    because the notes layer also follows a note to a changed paragraph. None if the page could not be opened."""
    if not page.exists():
        return []
    try:
        r = subprocess.run([PLAYWRIGHT_PY, "-c", _ORPHANS, str(page)], capture_output=True, text=True, timeout=120)
        ids = set(json.loads(r.stdout.strip().splitlines()[-1]))
    except Exception:
        return None
    return [n["num"] for n in notes if n["id"] in ids]


def to_review(n):
    """The author has something to review: an answer of Claude, or a changed paragraph under a note with text.
    An empty highlight whose paragraph changed does not count, although its card shows a Reviewed button
    (author, 2026-12-26): a rebuild of the page changes the "Rounds" table and the items."""
    if n.get("status") and not n.get("reviewed"):
        return True
    return bool(n.get("was") and ((n.get("text") or "").strip() or n.get("status")))


def to_answer(n):
    """The author wrote or queued something that Claude has not answered."""
    return bool(n.get("ai") or ((n.get("text") or "").strip() and not n.get("status")))


def decisions(json_path):
    data, _ = load(json_path)
    jp = Path(json_path).resolve()
    saved = read_decisions(jp, data["items"])
    if saved is None:
        print(f"No {jp.stem}.decisions.js: every item is undecided.")
        saved = {}
    groups = {"accept": [], "reject": [], None: []}
    for it in data["items"]:
        mark = f" [in the notes, {it['applied']}]" if it.get("applied") else ""
        groups[saved.get(it["id"])].append(
            f"{it['id']} ({it.get('action')}, line {it.get('line')}): {it.get('file') or it.get('section')}{mark}")
    for k, name in (("accept", "Accepted"), ("reject", "Rejected"), (None, "Undecided")):
        print(f"{name} ({len(groups[k])}):" + "".join("\n  " + x for x in groups[k]))
    todo = [it["id"] for it in data["items"] if saved.get(it["id"]) == "accept" and not it.get("applied")]
    print(f"Accepted, not yet in the notes: {todo or 'none'}")
    nf = jp.with_name(jp.stem + ".notes.js")
    open_notes, unanswered, gone = [], [], []
    if nf.exists():
        s = nf.read_text()
        notes = json.loads(s[s.index("{"):s.rindex("}") + 1])["notes"]
        open_notes = [n["num"] for n in notes if to_review(n)]
        unanswered = [n["num"] for n in notes if to_answer(n)]
        gone = unattached_notes(jp.with_suffix(".html"), notes)
    print(f"Notes for the author to review: {open_notes or 'none'}")
    print(f"Notes for Claude to answer: {unanswered or 'none'}")
    print("Notes not on the page (the page lists them under \"unattached\"; name them to the author): "
          + ("not checked: the page could not be opened in headless Chromium" if gone is None else str(gone or "none")))
    split = sorted({tuple(sorted([i, *w])) for i, w in link_groups(data).items() if len({saved.get(x) for x in [i, *w]}) > 1})
    if split:
        print("Linked items with different choices (choose again on one of them): " + "; ".join(", ".join(g) for g in split))
    rnd, _, state = last_round(jp, data)
    ready = not groups[None] and not open_notes and not unanswered and not split
    print(f"Round {rnd['id']}: " + {"applied": "applied", "complete": "complete (the author clicked \"Round complete\")",
                                   "open": "open"}[state])
    done = ready and state != "open"
    print("Review complete: " + ("yes" if done else "no. Everything is decided and reviewed; only the author's click on "
                                 "\"Round complete\" is missing. notes.md stays unchanged until then." if ready else "no. notes.md stays unchanged until every item is "
                                 "accepted or rejected, linked items agree and every note is answered and reviewed."))
    print("Notes on items: python3 ~/.claude/skills/html-notes/scripts/resolve_notes.py "
          f"{jp.with_suffix('.html')} list --all")
    return done


def new_round(json_path, pdf=None, source=""):
    """Start a round. Its reviewed version is the one printed on the PDF, or else the last commit of
    notes.md, which must equal the working copy. Items of the round get "round": <id>."""
    jp = Path(json_path).resolve()
    data = json.loads(jp.read_text())
    last = data["rounds"][-1] if data.get("rounds") else None
    if pdf and last and last.get("pdfs") and not last.get("applied"):
        # A second PDF transfer while the transfer round is open joins that round (author, 2026-12-24).
        top, rel = notes_repo(data, jp.parent.parent)
        txt = subprocess.run(["pdftotext", "-layout", str(pdf), "-"], capture_output=True, text=True, check=True).stdout
        m = re.search(r"Version of these notes:\s*([0-9a-f]{12})", txt)
        if not m:
            sys.exit(f"{pdf} shows no 'Version of these notes'. Print the notes again from the site.")
        if m.group(1) != last["reviewed"]["version"]:
            sys.exit(f"{pdf} shows version {m.group(1)}, but round {last['id']} reviews version "
                     f"{last['reviewed']['version']}: print the notes of that version, or close the round first.")
        last["pdfs"].append(Path(pdf).name)
        last["source"] = last["source"] + f" + PDF {Path(pdf).name}"
        jp.write_text(json.dumps(data, indent=1, ensure_ascii=False) + "\n")
        print(f"added {Path(pdf).name} to the open round {last['id']}. Give each new item \"round\": \"{last['id']}\".")
        return
    if data.get("rounds") and not decisions(json_path):
        sys.exit(f"Round {data['rounds'][-1]['id']} is not complete: the author decides every item, marks every note Reviewed, and clicks \"Round complete\" first.")
    if data.get("rounds"):
        # One request of the author = one round; a round is closed only when it is decided AND applied.
        last = data["rounds"][-1]["id"]
        js = jp.with_name(jp.stem + ".decisions.js")
        dec = {}
        if js.exists():
            t = js.read_text()
            dec = json.loads(t[t.index("{"):t.rindex("}") + 1]).get("decisions", {})
        todo = [it["id"] for it in data["items"]
                if it.get("round") == last and dec.get(it["id"]) == "accept" and not it.get("applied")]
        if todo:
            sys.exit(f"Round {last} is not applied: {len(todo)} accepted items are not in the notes "
                     f"({', '.join(todo[:5])}{', ...' if len(todo) > 5 else ''}). Apply them and run --applied first.")
    top, rel = notes_repo(data, jp.parent.parent)
    if pdf:
        txt = subprocess.run(["pdftotext", "-layout", str(pdf), "-"], capture_output=True, text=True, check=True).stdout
        m = re.search(r"Version of these notes:\s*([0-9a-f]{12})", txt)
        if not m:
            sys.exit(f"{pdf} shows no 'Version of these notes'. Print the notes again from the site.")
        want = m.group(1)
        commit = next((c for c in git(top, "log", "--format=%H", "--", rel).split()
                       if version(git(top, "show", f"{c}:{rel}")) == want), None)
        if not commit:
            sys.exit(f"No commit of {rel} has version {want}: the PDF was printed from uncommitted notes. "
                     "Find or commit that text first.")
        source = f"{source} (PDF {Path(pdf).name})" if source else f"PDF {Path(pdf).name}"
    else:
        commit = git(top, "log", "-1", "--format=%H", "--", rel).strip()
        if version(git(top, "show", f"{commit}:{rel}")) != version((top / rel).read_text()):
            sys.exit(f"{rel} has uncommitted changes: commit it before a review.")
    info = commit_info(top, commit)
    info["version"] = version(git(top, "show", f"{commit}:{rel}"))
    rid = f"R{len(data.get('rounds', [])) + 1}"
    rnd = {"id": rid, "reviewed": info, "source": source or "Claude's automated review"}
    if pdf:
        rnd["pdfs"] = [Path(pdf).name]
    data.setdefault("rounds", []).append(rnd)
    jp.write_text(json.dumps(data, indent=1, ensure_ascii=False) + "\n")
    print(f"round {rid}: notes.md at {info['commit'][:7]} ({info['date']}, {', '.join(info['branches'])}), version {info['version']}. "
          f'Give each new item "round": "{rid}".')


def mark_applied(commit, json_path, checks=()):
    """After the accepted items are in notes.md (site commit <commit>), mark them on the page."""
    jp = Path(json_path).resolve()
    data = json.loads(jp.read_text())
    if not decisions(json_path):
        sys.exit("The review is not complete: nothing marked.")
    dec = read_decisions(jp, data["items"]) or {}
    new = [it["id"] for it in data["items"] if dec.get(it["id"]) == "accept" and not it.get("applied")]
    top, rel = notes_repo(data, jp.parent.parent)
    if git(top, "status", "--porcelain", "--", rel).strip():
        sys.exit(f"{rel} has uncommitted changes: commit the site first.")
    if version(git(top, "show", f"{commit}:{rel}")) != version((top / rel).read_text()):
        sys.exit(f"{rel} at {commit} differs from the working copy: give the commit that applied the items.")
    info = commit_info(top, commit)
    for it in data["items"]:
        if it["id"] in new:
            it["applied"] = info["commit"][:7]
    for r in data["rounds"]:
        if any(round_of(data, it) == r["id"] and it["id"] in new for it in data["items"]):
            r["applied"] = info
            r["checks"] = r.get("checks", []) + list(checks)
    no_files = [i for i in new if not next(it for it in data["items"] if it["id"] == i).get("also_changed")]
    if no_files:
        print(f"note: no also_changed for {no_files} (only notes.md changed, or not yet recorded)")
    jp.write_text(json.dumps(data, indent=1, ensure_ascii=False) + "\n")
    print(f"marked {len(new)} items as in the notes at {commit}: {new}")
    build(json_path)


if __name__ == "__main__":
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    if not args:
        sys.exit(__doc__)
    if "--applied" in sys.argv:
        argv, checks, rest = sys.argv[1:], [], []
        i = 0
        while i < len(argv):
            if argv[i] == "--check":
                checks.append(argv[i + 1]); i += 2
            else:
                rest.append(argv[i]); i += 1
        pos = [a for a in rest if not a.startswith("--")]
        if len(pos) != 2:
            sys.exit('usage: review_html.py --applied <site commit> [--check "<check and result>" ...] <items.json>')
        mark_applied(pos[0], pos[1], checks)
    elif "--new-round" in sys.argv:
        argv = sys.argv[1:]
        pdf = argv[argv.index("--pdf") + 1] if "--pdf" in argv else None
        request = argv[argv.index("--request") + 1] if "--request" in argv else ""
        mark_pos = [a for a in argv if a.endswith(".json")]
        new_round(mark_pos[0], pdf, request)
    elif "--decisions" in sys.argv:
        decisions(args[0])
    else:
        build(args[0])
