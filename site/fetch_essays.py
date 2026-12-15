#!/usr/bin/env python3
"""Refresh site/data/essays.json from the public Work3 Substack archive.

Run by hand, then rebuild with site/build.py. There is no scheduled GitHub
Action: a commit to main publishes work3.ai immediately.
Posts before 2025 are left out until that archive is explicitly included.
"""

import json
import urllib.parse
import urllib.request
from datetime import date
from pathlib import Path

ARCHIVE = "https://wrk3.substack.com/api/v1/archive?sort=new&limit=12"
OUT = Path(__file__).resolve().parent / "data" / "essays.json"


def fetch(cursor=None):
    url = ARCHIVE
    if cursor:
        url += "&cursor=" + urllib.parse.quote(cursor)
    request = urllib.request.Request(url, headers={"User-Agent": "work3-site-builder"})
    with urllib.request.urlopen(request, timeout=40) as response:
        return json.load(response)


def main():
    seen = set()
    posts = []
    cursor = None
    for _ in range(40):
        data = fetch(cursor)
        batch = data.get("posts") or []
        if not batch:
            break
        added = 0
        for post in batch:
            if post["id"] in seen:
                continue
            seen.add(post["id"])
            added += 1
            if post["post_date"] < "2025-01-01":
                continue
            posts.append(
                {
                    "title": post.get("title") or "",
                    "subtitle": post.get("subtitle") or "",
                    "slug": post.get("slug") or "",
                    "date": post.get("post_date") or "",
                    "audience": post.get("audience") or "",
                    "url": post.get("canonical_url") or f"https://wrk3.substack.com/p/{post.get('slug')}",
                    "authors": [b.get("name") for b in (post.get("publishedBylines") or []) if b.get("name")],
                    "wordcount": post.get("wordcount"),
                }
            )
        cursor = data.get("nextCursor")
        oldest = batch[-1]["post_date"]
        if not cursor or added == 0 or oldest < "2025-01-01":
            break
    posts.sort(key=lambda post: post["date"], reverse=True)
    payload = {
        "source": "https://wrk3.substack.com/api/v1/archive?sort=new",
        "fetched_at": date.today().isoformat(),
        "note": "Snapshot baked into the site. Posts before 2025 are excluded until Matteo decides whether to import the Workforce Futurist archive. The site does not fetch Substack at runtime.",
        "posts": posts,
    }
    OUT.write_text(json.dumps(payload, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print(f"wrote {len(posts)} posts to {OUT}")


if __name__ == "__main__":
    main()
