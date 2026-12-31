#!/usr/bin/env python3
"""Look up the PrivateGPT documentation (docs.privategpt.dev) as Markdown.

Standard library only. Pages are cached for one day in ~/.cache/privategpt-docs;
if the network is down, a stale cached copy is used and a note goes to stderr.

  pgptdocs.py index [WORD...] [--guides | --api]
  pgptdocs.py search WORD... [--guides | --api] [--max N]
  pgptdocs.py page URL_OR_PATH [--grep REGEX] [--max N]
"""
import argparse
import hashlib
import os
import re
import sys
import time
import urllib.request
from concurrent.futures import ThreadPoolExecutor

BASE = "https://docs.privategpt.dev"
CACHE = os.path.expanduser("~/.cache/privategpt-docs")
TTL = 24 * 3600
LINK = re.compile(r"^- \[(.+?)\]\((\S+?)\)(?::\s*(.*))?$")


def fetch(url, ttl=TTL):
    os.makedirs(CACHE, exist_ok=True)
    path = os.path.join(CACHE, hashlib.sha1(url.encode()).hexdigest()[:16] + ".txt")
    if os.path.exists(path) and time.time() - os.path.getmtime(path) < ttl:
        with open(path, encoding="utf-8") as f:
            return f.read()
    try:
        req = urllib.request.Request(url, headers={"User-Agent": "privategpt-docs-skill"})
        with urllib.request.urlopen(req, timeout=20) as r:
            text = r.read().decode("utf-8", "replace")
        with open(path, "w", encoding="utf-8") as f:
            f.write(text)
        return text
    except Exception as e:
        if os.path.exists(path):
            print(f"[offline: using stale cache for {url}: {e}]", file=sys.stderr)
            with open(path, encoding="utf-8") as f:
                return f.read()
        raise SystemExit(f"cannot fetch {url}: {e}")


def load_index():
    """Return [(kind, title, url, summary)], kind is 'guide' or 'api'."""
    entries, kind = [], None
    for line in fetch(BASE + "/llms.txt").splitlines():
        if line.startswith("## "):
            head = line[3:].strip().lower()
            kind = "guide" if head == "docs" else "api" if head == "api docs" else None
            continue
        m = LINK.match(line.strip())
        if m and kind:
            entries.append((kind, m.group(1), m.group(2), m.group(3) or ""))
    return entries


def pick(entries, args):
    if args.guides:
        return [e for e in entries if e[0] == "guide"]
    if args.api:
        return [e for e in entries if e[0] == "api"]
    return entries


def short(url):
    return url[len(BASE):] if url.startswith(BASE) else url


def clean(md):
    """Drop the 'for AI agents' preamble every page starts with."""
    lines = md.splitlines()
    while lines and (lines[0].startswith("> For ") or not lines[0].strip()):
        lines.pop(0)
    return "\n".join(lines)


def page_url(arg):
    url = arg if arg.startswith("http") else BASE + "/" + arg.lstrip("/")
    url = url.split("#")[0].rstrip("/")
    return url if url.endswith((".md", ".json", ".yaml", ".txt")) else url + ".md"


def cmd_index(args):
    words = [w.lower() for w in args.words]
    n = 0
    for kind, title, url, summary in pick(load_index(), args):
        hay = f"{title} {url} {summary}".lower()
        if all(w in hay for w in words):
            n += 1
            print(f"{short(url)}  [{kind}]  {title}" + (f": {summary}" if summary else ""))
    if not n:
        print("no index entries match; try fewer words, or `search` for full text")


def cmd_search(args):
    words = [w.lower() for w in args.words]
    entries = pick(load_index(), args)
    with ThreadPoolExecutor(8) as ex:
        texts = list(ex.map(lambda e: clean(fetch(e[2])), entries))
    hits = 0
    for (kind, title, url, _), text in zip(entries, texts):
        if not all(w in text.lower() for w in words):
            continue
        heading, shown = "", []
        in_code = False
        for line in text.splitlines():
            if line.startswith("```"):
                in_code = not in_code
            elif line.startswith("#") and not in_code:
                heading = line.lstrip("# ").strip()
            if any(w in line.lower() for w in words) and line.strip():
                shown.append(f"    [{heading}] {line.strip()[:160]}")
        hits += 1
        print(f"{short(url)}  [{kind}]  {title}  ({len(shown)} lines)")
        print("\n".join(shown[: args.max]))
        if len(shown) > args.max:
            print(f"    ... {len(shown) - args.max} more; read the page")
    if not hits:
        print("no page contains all those words; try fewer words or a synonym")


def cmd_page(args):
    url = page_url(args.target)
    text = clean(fetch(url))
    print(f"<!-- source: {url[:-3] if url.endswith('.md') else url} -->")
    if args.grep:
        rx = re.compile(args.grep, re.I)
        sections, cur, in_code = [], [], False
        for line in text.splitlines():
            if line.startswith("```"):
                in_code = not in_code
            if re.match(r"#{1,4} ", line) and not in_code and cur:
                sections.append(cur)
                cur = []
            cur.append(line)
        sections.append(cur)
        kept = ["\n".join(s) for s in sections if rx.search("\n".join(s))]
        text = "\n\n".join(kept) if kept else f"no section matches /{args.grep}/"
    if args.max and len(text) > args.max:
        text = text[: args.max] + f"\n\n[cut at {args.max} chars; use --grep or a larger --max]"
    print(text)


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = p.add_subparsers(dest="cmd", required=True)
    for name, fn in (("index", cmd_index), ("search", cmd_search)):
        s = sub.add_parser(name)
        s.add_argument("words", nargs="*" if name == "index" else "+")
        g = s.add_mutually_exclusive_group()
        g.add_argument("--guides", action="store_true", help="guide pages only")
        g.add_argument("--api", action="store_true", help="API reference pages only")
        if name == "search":
            s.add_argument("--max", type=int, default=6, help="matching lines shown per page")
        s.set_defaults(fn=fn)
    s = sub.add_parser("page")
    s.add_argument("target")
    s.add_argument("--grep", help="keep only sections matching this regex")
    s.add_argument("--max", type=int, default=0, help="cut output at N characters")
    s.set_defaults(fn=cmd_page)
    args = p.parse_args()
    args.fn(args)


if __name__ == "__main__":
    main()
