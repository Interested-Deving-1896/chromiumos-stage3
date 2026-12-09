#!/usr/bin/env python3
"""Read-only, bounded discovery of public Chromium Google Groups archive pages."""
from __future__ import annotations
import argparse
from datetime import datetime, timezone
from hashlib import sha256
from html.parser import HTMLParser
import json
import re
import sys
from urllib.error import HTTPError, URLError
from urllib.request import Request, urlopen

GROUPS = {
    "chromium-dev": "https://groups.google.com/a/chromium.org/g/chromium-dev",
    "chromium-os-dev": "https://groups.google.com/a/chromium.org/g/chromium-os-dev",
}
CONVERSATION = re.compile(r"^/a/chromium\.org/g/(chromium-dev|chromium-os-dev)/c/([^/?#]+)")
MAX_BYTES = 5 * 1024 * 1024

class ArchiveParser(HTMLParser):
    def __init__(self, group: str):
        super().__init__(convert_charrefs=True)
        self.group = group
        self.items = []
        self.current = None
    def handle_starttag(self, tag, attrs):
        if tag != "a":
            return
        href = dict(attrs).get("href", "")
        match = CONVERSATION.match(href)
        if match and match.group(1) == self.group:
            self.current = {"url": f"https://groups.google.com/a/chromium.org/g/{match.group(1)}/c/{match.group(2)}", "conversation_id": match.group(2), "title": ""}
    def handle_data(self, data):
        if self.current is not None:
            self.current["title"] += data
    def handle_endtag(self, tag):
        if tag == "a" and self.current is not None:
            self.current["title"] = " ".join(self.current["title"].split())
            if self.current["title"]:
                self.items.append(self.current)
            self.current = None

def fetch(group: str, url: str) -> dict:
    request = Request(url, headers={"User-Agent": "ChromiumOS-Stage3-Public-Archive-Intake/1.0 (read-only; contact: project maintainers)", "Accept": "text/html"})
    with urlopen(request, timeout=30) as response:
        body = response.read(MAX_BYTES + 1)
        if len(body) > MAX_BYTES:
            raise ValueError(f"{group}: response exceeded {MAX_BYTES} bytes")
        if response.status != 200:
            raise ValueError(f"{group}: unexpected HTTP status {response.status}")
        content_type = response.headers.get("Content-Type", "")
        if "html" not in content_type.lower():
            raise ValueError(f"{group}: expected HTML, received {content_type!r}")
    text = body.decode("utf-8", errors="replace")
    parser = ArchiveParser(group)
    parser.feed(text)
    unique = {item["url"]: item for item in parser.items}
    items = sorted(unique.values(), key=lambda item: item["url"])
    return {
        "group": group, "archive_url": url, "retrieved_at": datetime.now(timezone.utc).isoformat(),
        "http_status": 200, "content_type": content_type, "raw_page_sha256": sha256(body).hexdigest(),
        "parser_version": 1, "items_found": len(items), "items": items,
        "completeness": "latest-visible-page-only",
    }

def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--group", choices=["all", *GROUPS], default="all")
    args = ap.parse_args()
    selected = GROUPS if args.group == "all" else {args.group: GROUPS[args.group]}
    results, errors = [], []
    for group, url in selected.items():
        try:
            results.append(fetch(group, url))
        except (HTTPError, URLError, TimeoutError, ValueError) as exc:
            errors.append({"group": group, "error": str(exc)})
    output = {"schema_version": 1, "retrieved_at": datetime.now(timezone.utc).isoformat(),
              "mode": "read-only-public-archive-discovery", "groups": results, "errors": errors}
    print(json.dumps(output, indent=2, sort_keys=True))
    return 1 if errors or not results else 0

if __name__ == "__main__":
    sys.exit(main())
