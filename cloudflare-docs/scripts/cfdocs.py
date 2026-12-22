#!/usr/bin/env python3
"""Search and read the Cloudflare developer docs (developers.cloudflare.com) as Markdown.

The site publishes machine-readable indexes: /llms.txt lists every product, /<product>/llms.txt
lists that product's pages, and /api/llms.txt lists the REST API reference. Every page is
available as Markdown at <page>/index.md. This script fetches those, caches them for a day,
and strips the page chrome so only the content is printed.

    cfdocs.py products [WORD ...]          products whose name/summary match (all words), with their slug
    cfdocs.py index PRODUCT [WORD ...]     pages of one product (e.g. workers, d1, zero-trust), filtered
    cfdocs.py search WORD [WORD ...]       search the page titles/summaries of the common deploy products
        [--in workers,pages,d1]            ... or of the products given
    cfdocs.py api WORD [WORD ...]          REST API methods; start with the product (api d1 query)
    cfdocs.py page URL_OR_PATH [--grep RE] [--max N]
                                           one page as Markdown; a path like /workers/static-assets/ works.
                                           --grep prints only sections whose heading or text matches.
    cfdocs.py refresh                      empty the cache

Matching is case-insensitive; every WORD must occur in the entry. Standard library only.
"""

from __future__ import annotations

import os
import re
import sys
import time
import urllib.request
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

BASE = "https://developers.cloudflare.com"
# The API index links to this host; the same pages are served under BASE/api.
API_HOST = "https://docs.cf-api-docs.workers.dev"
CACHE = Path(os.environ.get("CFDOCS_CACHE", Path.home() / ".cache" / "cfdocs"))
TTL = 24 * 3600
# The products most deployment questions touch; `search` scans these unless --in is given.
DEPLOY = ["workers", "pages", "d1", "cloudflare-one", "fundamentals", "dns", "ssl", "r2", "kv", "rules", "cache", "turnstile"]
# Names people use for a product whose docs live under another slug.
ALIASES = {"zero-trust": "cloudflare-one", "zerotrust": "cloudflare-one", "access": "cloudflare-one"}


def fetch(url: str) -> str:
    CACHE.mkdir(parents=True, exist_ok=True)
    key = CACHE / re.sub(r"[^A-Za-z0-9._-]+", "_", url.removeprefix(BASE))[:200]
    if key.exists() and time.time() - key.stat().st_mtime < TTL:
        return key.read_text().replace(API_HOST, BASE)
    req = urllib.request.Request(url, headers={"Accept": "text/markdown, text/plain", "User-Agent": "cfdocs-skill/1"})
    try:
        with urllib.request.urlopen(req, timeout=60) as r:
            text = r.read().decode("utf-8", "replace")
    except Exception as e:  # noqa: BLE001 - report any network/HTTP failure the same way
        if key.exists():
            print(f"[cfdocs: {url} failed ({e}); using cached copy]", file=sys.stderr)
            return key.read_text().replace(API_HOST, BASE)
        sys.exit(f"cfdocs: cannot fetch {url}: {e}")
    key.write_text(text)
    return text.replace(API_HOST, BASE)


def md_url(u: str) -> str:
    """Any docs URL or path -> its Markdown URL."""
    u = u.strip()
    if u.startswith("http"):
        u = re.sub(r"^https?://developers\.cloudflare\.com", "", u)
    if not u.startswith("/"):
        u = "/" + u
    u, _, frag = u.partition("#")
    if u.endswith(("llms.txt", ".md")):
        return BASE + u
    return BASE + u.rstrip("/") + "/index.md"


def entries(text: str):
    """Markdown list links: (title, url, summary). Relative URLs are made absolute."""
    for m in re.finditer(r"^\s*- \[([^\]]+)\]\(([^)]+)\)(?:(?::| —)\s*(.*))?$", text, re.M):
        title, url, summ = m.group(1), m.group(2), (m.group(3) or "").strip()
        yield title, (BASE + url if url.startswith("/") else url), summ


def product_entries(product: str, depth: int = 2):
    """A product's pages, following the nested llms.txt indexes some products use (Cloudflare One's
    access-controls/llms.txt, for one); the index links themselves are listed too."""
    product = ALIASES.get(product.strip("/").lower(), product)
    url = f"{BASE}/{product.strip('/')}/llms.txt"
    seen = set()

    def walk(u, d):
        if u in seen:
            return
        seen.add(u)
        for t, link, s in entries(fetch(u)):
            yield t, link, s
            if link.endswith("/llms.txt") and link.startswith(f"{BASE}/{product.strip('/').split('/')[0]}/") and d > 0:
                yield from walk(link, d - 1)

    yield from walk(url, depth)


def matches(words, *fields) -> bool:
    hay = " ".join(fields).lower()
    return all(w.lower() in hay for w in words)


def show(rows, limit=60):
    rows = list(rows)
    for t, u, s in rows[:limit]:
        print(f"- {t}\n  {u}" + (f"\n  {s}" if s else ""))
    if len(rows) > limit:
        print(f"... {len(rows) - limit} more; add words to narrow it")
    if not rows:
        print("(no match; try fewer or other words)")


def cmd_products(words):
    rows = []
    for t, u, s in entries(fetch(BASE + "/llms.txt")):
        slug = u.removeprefix(BASE + "/").removesuffix("/llms.txt")
        if matches(words, t, s, slug, *(a.replace("-", " ") for a, p in ALIASES.items() if p == slug)):
            rows.append((f"{t}  [{slug}]", u, s))
    show(rows, 200)


def cmd_index(product, words):
    rows = entries(fetch(BASE + "/api/llms.txt")) if product == "api" else product_entries(product)
    show([e for e in rows if matches(words, e[0], e[1], e[2])], 80)


def cmd_search(words, products):
    rows = []
    for p in products:
        for t, u, s in product_entries(p):
            if matches(words, t, u, s):
                rows.append((f"[{p}] {t}", u, s))
    show(rows, 60)


def api_index(url: str):
    """One API section page: (its subsections as (title, url), its methods as (title, 'VERB /path', url))."""
    md = fetch(url)
    part = lambda h: (re.split(rf"(?m)^## {h}\s*$", md) + [""])[1].split("\n## ")[0]
    page = lambda u: u.rstrip("/") + "/index.md"
    subs = [(t, page(u)) for t, u, _ in entries(part("Sections"))]
    ops = [(m[1], m[3], page(m[2])) for m in re.finditer(r"^- \[([^\]]+)\]\(([^)]+)\) — `([A-Z]+ /[^`]*)`", part("Operations"), re.M)]
    return subs, ops


def api_walk(roots, words=()):
    """The sections below the given (name, url) roots, level by level: (name, url, methods). With words,
    where some subsections of a section are named by a word, only those are followed (far fewer pages)."""
    def load(node):
        try:
            return node, api_index(node[1])
        except SystemExit as e:  # one missing page must not end the search
            print(e, file=sys.stderr)
            return node, ([], [])

    found, level = [], list(roots)
    with ThreadPoolExecutor(8) as pool:
        while level:
            below = []
            for (name, url), (subs, ops) in pool.map(load, level):
                found.append((name, url, ops))
                named = [x for x in subs if any(w in x[0].lower() for w in words)]
                below += [(f"{name} > {t}", u) for t, u in named or subs]
            level = below
    return found


def cmd_api(words):
    """Methods whose section, title or path contains every word. The first words choose the product:
    its exact name, else names containing the first word, else Zero Trust (which holds Access, Gateway, ...)."""
    plain = lambda x: re.sub(r"[-_ ]+", " ", x).lower()
    words = plain(" ".join(words)).split()
    tops = [(t, re.sub(r"llms\.txt$", "index.md", u)) for t, u, _ in entries(fetch(BASE + "/api/llms.txt")) if u.endswith("/llms.txt")]
    roots = next((r for k in range(len(words), 0, -1) if (r := [n for n in tops if plain(n[0]) == " ".join(words[:k])])), None)
    roots = roots or [n for n in tops if words[0] in plain(n[0])][:6] or [n for n in tops if n[0] == "Zero Trust"]
    if [plain(n[0]) for n in roots] == [" ".join(words)]:  # only a product's name: its own page is enough
        subs, ops = api_index(roots[0][1])
        show([(f"{t}: {verb}", u, "") for t, verb, u in ops] + [(f"section: {t}", u, "") for t, u in subs])
        print("(add a section or method word to search inside)")
        return
    find = lambda secs: [(n, u, h) for n, u, ops in secs if (h := [o for o in ops if all(w in plain(f"{n} {o[0]} {o[1]}") for w in words)])]
    sections = api_walk(roots, words)
    found = find(sections)
    if not found:  # the named sections did not have it: read the whole product
        sections = api_walk(roots)
        found = find(sections)
    shown = 0
    for name, url, hits in found:
        if shown < 60:
            print(f"## {name}  ({url.removesuffix('index.md')})")
            for t, verb, u in hits:
                print(f"- {t}: {verb}\n  {u}")
        shown += len(hits)
    if shown > 60:
        print(f"... {shown} methods match; add words to narrow it")
    if not shown:
        print(f"(no method matches {' '.join(words)!r}; sections searched:)")
        show([(n, u, "") for n, u, _ in sections], 40)
    print("\nA method page: cfdocs.py page <its URL>   (add --grep 'Body|Parameters' to skip the response models)")


CHROME = [
    r"^\[Skip to content\]\(#[^)]*\)\s*$",
    r"^> (Documentation Index|Fetch the complete documentation index|Use this file to discover).*$",
    r"^(Copy Markdown|Copy page)\s*$",
    r"^Open in \*\*Claude\*\*.*$",
    r"^\*\*Copy Markdown\*\*.*$",
    r"^\[Link to this property\]\(.*\)\s*$",
    r"^(Was this helpful\?|YesNo)\s*$",
]


def clean(md: str) -> str:
    md = re.sub(r"\A---\n.*?\n---\n", "", md, flags=re.S)
    md = re.split(r"(?m)^## On this page\s*$", md)[0]  # the footer: page outline, logo, JSON-LD  # front matter (title/description kept below in the H1)
    lines = [l for l in md.splitlines() if not any(re.match(p, l) for p in CHROME)]
    md = "\n".join(lines)
    md = re.sub(r'<a href="[^"]*">Link to this property</a>', "", md)  # API reference anchors
    md = re.sub(r"</?(details|summary)>", "", md)
    md = re.sub(r"Last updated ([^|]+)\|.*", r"(Last updated \1)", md)
    md = re.sub(r"\n{3,}", "\n\n", md)
    return md.strip() + "\n"


def cmd_page(target, grep=None, maxchars=40000):
    url = md_url(target)
    md = clean(fetch(url))
    if grep:
        rx = re.compile(grep, re.I)
        parts = re.split(r"(?m)^(?=#{1,6} )", md)
        keep = [p for p in parts if rx.search(p)]
        md = "\n".join(keep) if keep else f"(no section matches /{grep}/; showing the start)\n\n" + md[:4000]
    print(f"Source: {url.removesuffix('index.md')}\n")
    if len(md) > maxchars:
        print(md[:maxchars] + f"\n\n[... truncated at {maxchars:,} of {len(md):,} characters; use --grep or --max]")
    else:
        print(md)


def main(argv):
    if not argv or argv[0] in ("-h", "--help"):
        print(__doc__)
        return
    cmd, rest = argv[0], argv[1:]
    if cmd == "products":
        cmd_products(rest)
    elif cmd == "index" and rest:
        cmd_index(rest[0], rest[1:])
    elif cmd == "search" and rest:
        prods = DEPLOY
        if "--in" in rest:
            i = rest.index("--in")
            prods, rest = rest[i + 1].split(","), rest[:i] + rest[i + 2:]
        cmd_search(rest, prods)
    elif cmd == "api" and rest:
        cmd_api(rest)
    elif cmd == "page" and rest:
        grep = maxc = None
        if "--grep" in rest:
            i = rest.index("--grep"); grep = rest[i + 1]; rest = rest[:i] + rest[i + 2:]
        if "--max" in rest:
            i = rest.index("--max"); maxc = int(rest[i + 1]); rest = rest[:i] + rest[i + 2:]
        cmd_page(rest[0], grep, maxc or 40000)
    elif cmd == "refresh":
        for f in CACHE.glob("*"):
            f.unlink()
        print(f"emptied {CACHE}")
    else:
        print(__doc__)
        sys.exit(2)


if __name__ == "__main__":
    main(sys.argv[1:])
