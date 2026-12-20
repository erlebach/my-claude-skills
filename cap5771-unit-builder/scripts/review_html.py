#!/usr/bin/env python3
"""Build the HTML review page of a unit's notes from its items file, or read the author's decisions.

Build:      uv run --no-project --with markdown python review_html.py notes_pdf/<unit>_<stamp>_claude-review.json
Decisions:  python3 review_html.py --decisions notes_pdf/<unit>_<stamp>_claude-review.json

The page is notes_pdf/<unit>_<stamp>_claude-review.html. Each item has an "Accept" and a "Reject" box;
both start unchecked, and Claude's suggestion colors one of them (green: accept, red: reject). In Chrome,
the author connects the folder once; every change is then written to
notes_pdf/<unit>_<stamp>_claude-review.decisions.js. The browser also keeps a copy in localStorage.
The build adds the html-notes layer (comments in <unit>_<stamp>_claude-review.notes.js) and keeps
an existing notes file. Format of the items file: notes_pdf/review_items_schema.md.
"""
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
         15: "Why? not answered", 16: "Correct but imprecise", 17: "Weak example", 18: "Term used before it is defined"}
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


def load(json_path):
    data = json.loads(Path(json_path).read_text())
    root = Path(json_path).resolve().parent.parent
    notes = (root / data["notes_file"]).read_text()
    bad = [it["id"] for it in data["items"] if it["quote"] not in notes]
    ids = [it["id"] for it in data["items"]]
    dup = sorted({i for i in ids if ids.count(i) > 1})
    if bad or dup:
        sys.exit(f"Quote not found in {data['notes_file']}: {bad}; duplicate ids: {dup}")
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
    yours = (f'<div class="yours"><b>Your comment (PDF page {it.get("page", "?")}):</b> {md(it.get("comment", ""), notes_url)}</div>'
             if human else "")
    return f"""
<section class="item {it.get('verdict', 'valid')} {action}{' human' if human else ''}" id="{it['id']}" data-id="{it['id']}" data-kind="{it.get('kind', 14)}" data-default="{str(bool(it.get('accept_default'))).lower()}">
  <div class="ihead">
    <label class="acc{' sugg' if it.get('accept_default') else ''}"><input type="checkbox" class="accept" aria-describedby="{it['id']}-t"> Accept</label>
    <label class="rej{'' if it.get('accept_default') else ' sugg'}"><input type="checkbox" class="reject" aria-describedby="{it['id']}-t"> Reject</label>
    <span class="iid" id="{it['id']}-t">{it['id']}</span>{'<span class="badge human">your comment</span>' if human else ''}
    <span class="kind">{it.get('kind', '')}. {html.escape(kind)}</span>
    <span class="badge {it.get('verdict', 'valid')}">{it.get('verdict', 'valid')}</span>
    <span class="conf">confidence: {it.get('confidence', '')}</span>
  </div>
  <div class="loc">Line {it.get('line', '?')} · <a href="{link}" target="_blank" rel="noopener">{html.escape(it.get('section', ''))} ↗</a> <span class="runs">({html.escape(runs)})</span></div>
  {yours}
  <div class="now"><b>Now:</b><blockquote>{md(it['quote'], notes_url)}</blockquote></div>
  <div class="problem"><b>{'My answer' if human else 'Problem'}:</b> {md(it.get('problem', ''), notes_url)}</div>
  <div class="change"><b>{label}:</b> {md(it.get('change', ''), notes_url)}</div>
  {also}
</section>"""


CSS = """
:root { --nobg:#fde8e6; --no:#a3261b; --ink:#1d2430; --dim:#5b6575; --line:#d9dee6; --ok:#1f7a4d; --okbg:#e7f5ee; --warn:#8a5a00; --warnbg:#fff4dc; --q:#3b4fa8; --qbg:#eaeefc; }
* { box-sizing: border-box; }
body { font: 17px/1.55 Georgia, "Times New Roman", serif; color: var(--ink); margin: 0; background: #fafbfc; }
main { max-width: 860px; margin: 0 auto; padding: 1rem 1.2rem 6rem; }
h1 { font: 600 1.6rem/1.25 system-ui, sans-serif; margin: 1.2rem 0 .4rem; }
h2 { font: 600 1.15rem/1.3 system-ui, sans-serif; margin: 2rem 0 .6rem; padding-top: .4rem; border-top: 1px solid var(--line); }
.meta { color: var(--dim); font-size: .95rem; }
.meta li { margin: .15rem 0; }
#bar { position: sticky; top: 0; z-index: 5; background: #fff; border-bottom: 1px solid var(--line); font: 14px/1.4 system-ui, sans-serif; }
#bar .in { max-width: 860px; margin: 0 auto; padding: .5rem 1.2rem; display: flex; flex-wrap: wrap; gap: .5rem; align-items: center; }
#bar button, #bar select { font: inherit; padding: .25rem .6rem; border: 1px solid #b8c0cc; border-radius: 6px; background: #fff; cursor: pointer; }
#bar button[aria-pressed="true"] { background: #1d2430; color: #fff; border-color: #1d2430; }
#count { font-weight: 600; margin-right: .5rem; }
#kind { max-width: 12rem; }
#sync { margin-left: auto; }
#sync.off { color: #a3261b; } #sync.on { color: var(--ok); }
.item { background: #fff; border: 1px solid var(--line); border-left: 5px solid var(--ok); border-radius: 8px; padding: .7rem 1rem .5rem; margin: .9rem 0; }
.item.doubtful { border-left-color: #c28a00; }
.item.question { border-left-color: var(--q); }
.item.rejected { opacity: .62; }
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
.yours { background: var(--qbg); border-radius: 6px; padding: .35rem .7rem; margin: .4rem 0; }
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
  let state = {updated: null, decisions: {}};
  const upgrade = d => { const out = {};
    for (const [id, v] of Object.entries(d || {})) {
      if (v === 'accept' || v === 'reject') out[id] = v;
      else if (typeof v === 'boolean') { const it = items.find(x => x.dataset.id === id);
        if (it && v !== (it.dataset.default === 'true')) out[id] = v ? 'accept' : 'reject'; } }
    return out; };
  const file = window.REVIEW_DECISIONS && window.REVIEW_DECISIONS.page === STEM ? window.REVIEW_DECISIONS : null;
  let local = null; try { local = JSON.parse(localStorage.getItem(KEY) || 'null'); } catch (e) {}
  for (const src of [file, local].filter(Boolean).sort((a, b) => (a.updated || '').localeCompare(b.updated || '')))
    state.decisions = upgrade(src.decisions), state.updated = src.updated;
  const undecided = () => items.filter(it => !state.decisions[it.dataset.id]);
  const paint = () => {
    let a = 0, r = 0;
    items.forEach(it => { const d = state.decisions[it.dataset.id];
      acc[it.dataset.id].checked = d === 'accept'; rej[it.dataset.id].checked = d === 'reject';
      it.classList.toggle('rejected', d === 'reject'); it.classList.toggle('undecided', !d);
      if (d === 'accept') a++; if (d === 'reject') r++; });
    const u = items.length - a - r;
    document.getElementById('count').textContent = `${a} accepted, ${r} rejected`;
    const todo = document.getElementById('todo');
    todo.textContent = u ? `${u} undecided` : 'All items decided'; todo.classList.toggle('done', !u);
    applyFilter();
  };
  // step through the undecided items
  function step(dir) {
    const list = undecided().filter(it => !it.classList.contains('hidden'));
    if (!list.length) return;
    const y = window.scrollY + 80;
    const tops = list.map(it => it.getBoundingClientRect().top + window.scrollY);
    let k = dir > 0 ? tops.findIndex(t => t > y + 5) : tops.map((t, i) => [t, i]).filter(([t]) => t < y - 5).map(([, i]) => i).pop();
    if (k === -1 || k === undefined) k = dir > 0 ? 0 : list.length - 1;
    const it = list[k];
    window.scrollTo({top: tops[k] - 70, behavior: 'smooth'});
    it.classList.add('flash'); setTimeout(() => it.classList.remove('flash'), 1200);
  }
  document.getElementById('prev').addEventListener('click', () => step(-1));
  document.getElementById('next').addEventListener('click', () => step(1));
  // filters
  let filter = 'all', kind = '';
  function applyFilter() {
    items.forEach(it => { const on = state.decisions[it.dataset.id];
      const show = (filter === 'all' || (filter === 'acc' && on === 'accept') || (filter === 'rej' && on === 'reject') || (filter === 'und' && !on) ||
                    (filter === 'q' && it.classList.contains('question')) || (filter === 'human' && it.classList.contains('human')) || (filter === 'doubt' && it.classList.contains('doubtful')))
                   && (!kind || it.dataset.kind === kind);
      it.classList.toggle('hidden', !show); });
    document.querySelectorAll('h2[data-sec]').forEach(h => {
      const any = items.some(it => it.dataset.sec === h.dataset.sec && !it.classList.contains('hidden'));
      h.classList.toggle('hidden', !any); });
  }
  document.querySelectorAll('[data-filter]').forEach(b => b.addEventListener('click', () => {
    filter = b.dataset.filter; document.querySelectorAll('[data-filter]').forEach(x => x.setAttribute('aria-pressed', x === b)); applyFilter(); }));
  document.getElementById('kind').addEventListener('change', e => { kind = e.target.value; applyFilter(); });
  // saving
  const syncEl = document.getElementById('sync');
  // the folder to connect is the folder that holds this page
  const FOLDER = decodeURIComponent(location.pathname.replace(/\/[^/]*$/, '')) || '.';
  const FNAME = FOLDER.split('/').pop();
  const ASK = `click "Connect folder" and choose the folder ${FNAME} (${FOLDER}), which holds this page`;
  document.getElementById('connect').title = `Choose the folder ${FOLDER}, which holds this page. Every change is then saved to ${STEM}.decisions.js there.`;
  document.querySelectorAll('.folder').forEach(e => e.textContent = FOLDER);
  let dir = null;
  const idb = () => new Promise((ok, no) => { const r = indexedDB.open('review-decisions', 1);
    r.onupgradeneeded = () => r.result.createObjectStore('h'); r.onsuccess = () => ok(r.result); r.onerror = () => no(r.error); });
  const idbGet = async k => { const db = await idb(); return new Promise(ok => { const q = db.transaction('h').objectStore('h').get(k); q.onsuccess = () => ok(q.result); q.onerror = () => ok(null); }); };
  const idbPut = async (k, v) => { const db = await idb(); db.transaction('h', 'readwrite').objectStore('h').put(v, k); };
  const say = (t, ok) => { syncEl.textContent = t; syncEl.className = ok ? 'on' : 'off'; };
  async function write() {
    state.updated = new Date().toISOString();
    localStorage.setItem(KEY, JSON.stringify(state));
    if (!dir) { say(window.showDirectoryPicker ? 'Not saved to file: ' + ASK : 'Saved in this browser only (use Chrome to save to file)', false); return; }
    try {
      if ((await dir.queryPermission({mode: 'readwrite'})) !== 'granted') { say('Not saved to file: ' + ASK, false); return; }
      const fh = await dir.getFileHandle(STEM + '.decisions.js', {create: true}); const w = await fh.createWritable();
      await w.write('window.REVIEW_DECISIONS = ' + JSON.stringify({page: STEM, updated: state.updated, decisions: state.decisions}, null, 1) + ';\n');
      await w.close(); say('✓ Saved to ' + STEM + '.decisions.js', true);
    } catch (e) { say('Not saved: ' + e.message, false); }
  }
  document.getElementById('connect').addEventListener('click', async () => {
    try { const d = dir || await window.showDirectoryPicker({mode: 'readwrite'});
      if (dir) await dir.requestPermission({mode: 'readwrite'});
      try { await d.getFileHandle(STEM + '.html'); }
      catch (e) { say(`Wrong folder: "${d.name}" does not hold this page. Choose ${FNAME} (${FOLDER}).`, false); return; }
      dir = d; await idbPut(STEM, dir); write(); } catch (e) { say('Folder not connected: ' + ASK, false); }
  });
  document.getElementById('copy').addEventListener('click', () => {
    navigator.clipboard.writeText(JSON.stringify({page: STEM, updated: state.updated, decisions: state.decisions}, null, 1));
    say('Decisions copied to the clipboard', true); });
  document.getElementById('all').addEventListener('click', () => {
    if (!confirm('Accept every item? This replaces every Reject.')) return;
    items.forEach(it => state.decisions[it.dataset.id] = 'accept'); paint(); write(); });
  document.getElementById('clear').addEventListener('click', () => {
    if (!confirm('Clear every Accept and Reject?')) return;
    state.decisions = {}; paint(); write(); });
  // Accept and Reject exclude each other; a click on the checked box clears the item
  const choose = (id, v, on) => { if (on) state.decisions[id] = v; else delete state.decisions[id]; paint(); write(); };
  items.forEach(it => { const id = it.dataset.id;
    acc[id].addEventListener('change', e => choose(id, 'accept', e.target.checked));
    rej[id].addEventListener('change', e => choose(id, 'reject', e.target.checked)); });
  if (!window.showDirectoryPicker) document.getElementById('connect').classList.add('hidden');
  idbGet(STEM).then(async h => { if (h) { dir = h; const p = await h.queryPermission({mode: 'readwrite'});
      say(p === 'granted' ? '✓ Folder connected' : 'Not saved to file: ' + ASK, p === 'granted'); }
    else say(file ? 'Loaded ' + STEM + '.decisions.js' : 'Not saved to file yet', !!file); });
  paint();
})();
"""


def build(json_path):
    data, root = load(json_path)
    jp = Path(json_path).resolve()
    stem = jp.stem  # <unit>_<stamp>_claude-review
    saved = jp.with_name(stem + ".decisions.js")
    if saved.exists():
        ids = {it["id"] for it in data["items"]}
        old = json.loads(re.sub(r"^window\.REVIEW_DECISIONS\s*=\s*|;\s*$", "", saved.read_text().strip()))["decisions"]
        lost = sorted(set(old) - ids)
        if lost:
            sys.exit(f"{saved.name} has decisions for items not in {jp.name}: {lost}. "
                     "Item ids of a round must not change; a new review of a new version gets a new stamp (<unit>_<new stamp>_claude-review.json).")
    out = jp.with_suffix(".html")
    katex = Path("../course_site/static/katex")  # relative to notes_pdf/
    items = data["items"]
    n_valid = sum(it.get("verdict") == "valid" and it.get("action") != "question" for it in items)
    n_doubt = sum(it.get("verdict") == "doubtful" and it.get("action") != "question" for it in items)
    n_q = sum(it.get("action") == "question" for it in items)
    kinds = sorted({it.get("kind", 14) for it in items})
    kind_opts = "".join(f'<option value="{k}">{k}. {KINDS.get(k, "Other")} ({sum(it.get("kind") == k for it in items)})</option>' for k in kinds)
    body, sec = [], None
    for it in items:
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
<body data-stem="{stem}">
<div id="bar"><div class="in">
  <span id="todo" aria-live="polite"></span>
  <button id="prev" title="Previous undecided item" aria-label="Previous undecided item">◀</button>
  <button id="next" title="Next undecided item" aria-label="Next undecided item">▶</button>
  <span id="count"></span>
  <button id="all">Accept all</button>
  <button id="clear">Clear all</button>
  <button data-filter="all" aria-pressed="true">All</button>
  <button data-filter="und" aria-pressed="false">Undecided</button>
  <button data-filter="acc" aria-pressed="false">Accepted</button>
  <button data-filter="rej" aria-pressed="false">Rejected</button>
  <button data-filter="doubt" aria-pressed="false">Doubtful</button>
  <button data-filter="q" aria-pressed="false">Questions</button>
  <button data-filter="human" aria-pressed="false">Your comments</button>
  <select id="kind" aria-label="Kind of problem"><option value="">All kinds</option>{kind_opts}</select>
  <button id="connect">Connect folder</button>
  <button id="copy">Copy decisions</button>
  <span id="sync" aria-live="polite"></span>
</div></div>
<main>
<h1>{html.escape(title)}</h1>
<ul class="meta">
  <li><b>Notes:</b> <code>{html.escape(data['notes_file'])}</code> at commit <code>{html.escape(data.get('notes_commit', ''))}</code>; line numbers refer to it.</li>
  <li><b>Reviewer:</b> {html.escape(data.get('reviewer', ''))}, {html.escape(data.get('reviewed_on', ''))}. Numbers: <code>{html.escape(data.get('numbers_script', ''))}</code>.</li>
  <li><b>Items:</b> {len(items)}: {n_valid} valid, {n_doubt} doubtful, {n_q} question{'' if n_q == 1 else 's'}.</li>
  <li><b>How to use:</b> check Accept or Reject on every item. An accepted item will be applied. Every item starts undecided; the colored box is Claude's suggestion (green: accept, red: reject). ◀ ▶ go to the undecided items. The review is complete when every item is accepted or rejected and every note is marked Reviewed. To change a proposal or answer a question, add a note to the item (hover, then the gold +). In Chrome, click "Connect folder" once and choose the folder that holds this page, <code class="folder">notes_pdf</code>: every change is then saved to <code>{stem}.decisions.js</code> there. The section links open your preview on port 1313.</li>
</ul>
{''.join(body)}
</main>
<script>{JS}</script>
</body></html>
"""
    out.write_text(page)
    print(f"wrote {out} ({len(items)} items)")
    r = subprocess.run([sys.executable, str(ADD_NOTES), str(out)], capture_output=True, text=True)
    print((r.stdout + r.stderr).strip().splitlines()[-1] if (r.stdout + r.stderr).strip() else "add_notes: no output")


def decisions(json_path):
    data, _ = load(json_path)
    jp = Path(json_path).resolve()
    f = jp.with_name(jp.stem + ".decisions.js")
    saved = {}
    if f.exists():
        saved = json.loads(re.sub(r"^window\.REVIEW_DECISIONS\s*=\s*|;\s*$", "", f.read_text().strip()))["decisions"]
    else:
        print(f"No {f.name}: every item is undecided.")
    groups = {"accept": [], "reject": [], None: []}
    for it in data["items"]:
        v = saved.get(it["id"])
        if isinstance(v, bool):  # older pages: a value equal to the suggestion was not a choice
            v = None if v == bool(it.get("accept_default")) else ("accept" if v else "reject")
        groups[v if v in ("accept", "reject") else None].append(
            f"{it['id']} ({it.get('action')}, line {it.get('line')}): {it.get('section')}")
    for k, name in (("accept", "Accepted"), ("reject", "Rejected"), (None, "Undecided")):
        print(f"{name} ({len(groups[k])}):" + "".join("\n  " + x for x in groups[k]))
    nf = jp.with_name(jp.stem + ".notes.js")
    open_notes = []
    if nf.exists():
        s = nf.read_text()
        open_notes = [n["num"] for n in json.loads(s[s.index("{"):s.rindex("}") + 1])["notes"]
                      if n.get("ai") or not n.get("reviewed")]
    print(f"Notes not reviewed: {open_notes or 'none'}")
    done = not groups[None] and not open_notes
    print("Review complete: " + ("yes" if done else "no. notes.md stays unchanged until every item is "
                                 "accepted or rejected and every note is reviewed."))
    print("Notes on items: python3 ~/.claude/skills/html-notes/scripts/resolve_notes.py "
          f"{jp.with_suffix('.html')} list --all")


if __name__ == "__main__":
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    if not args:
        sys.exit(__doc__)
    (decisions if "--decisions" in sys.argv else build)(args[0])
