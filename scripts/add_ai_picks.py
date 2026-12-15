#!/usr/bin/env python3
"""Append a batch of AI viral picks to a day's data JSON, dedupe by URL, and rebuild.

Does not publish. After a successful add, run ./publish.sh from the repo root.

Usage:
  python3 scripts/add_ai_picks.py --picks picks.json --batch "14:40" --kind hourly
  python3 scripts/add_ai_picks.py --picks picks.json --batch "過夜 23:00–08:00" --kind overnight
  python3 scripts/add_ai_picks.py --picks picks.json --batch "14:40" --kind hourly --date 2026-11-25
"""
from __future__ import annotations

import argparse
import json
import os
import re
import subprocess
import sys
from datetime import date
from urllib.parse import urlparse

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
WEEK = "一二三四五六日"
STATUS_RE = re.compile(
    r"^https://x\.com/([^/]+)/status/(\d+)/?$", re.IGNORECASE
)


def today_taipei() -> str:
    # The box clock is already Asia/Taipei.
    return date.today().isoformat()


def short_label(d: str) -> str:
    y, m, dd = map(int, d.split("-"))
    return f"{m}/{dd}（{WEEK[date(y, m, dd).weekday()]}）"


def empty_day(d: str) -> dict:
    return {
        "date": d,
        "label": short_label(d),
        "tldr": [],
        "topics": [],
        "trends": [],
        "tech_topics": [],
        "tech_posts": [],
        "ai_picks": [],
    }


def canon_url(url: str) -> str:
    raw = (url or "").strip()
    if not raw:
        return ""
    raw = re.sub(
        r"^https?://((?:mobile|www)\.)?(?:twitter\.com|x\.com)/",
        "https://x.com/",
        raw,
        flags=re.IGNORECASE,
    )
    parts = urlparse(raw)
    path = (parts.path or "").rstrip("/")
    return f"https://x.com{path}" if path else ""


def status_parts(url: str) -> tuple[str, str]:
    m = STATUS_RE.match(url)
    if not m:
        return "", ""
    user, pid = m.group(1), m.group(2)
    if user.lower() in {"i", "intent", "share"}:
        return "", pid
    return user, pid


def load_json(path: str, default):
    if not os.path.exists(path):
        return default
    with open(path, encoding="utf-8") as f:
        return json.load(f)


def dump_json(path: str, data) -> None:
    os.makedirs(os.path.dirname(path) or ".", exist_ok=True)
    text = json.dumps(data, ensure_ascii=False, indent=2) + "\n"
    with open(path, "w", encoding="utf-8") as f:
        f.write(text)


def load_picks_file(path: str) -> list:
    data = load_json(path, None)
    if data is None:
        sys.exit(f"picks file not found: {path}")
    if isinstance(data, list):
        return data
    if isinstance(data, dict):
        if isinstance(data.get("items"), list):
            return data["items"]
        if isinstance(data.get("picks"), list):
            return data["picks"]
    sys.exit("picks file must be a JSON list, or an object with an items/picks array")


def existing_urls(day: dict, dedup: dict, day_date: str) -> set[str]:
    seen: set[str] = set()
    if dedup.get("date") == day_date:
        for u in dedup.get("urls") or []:
            c = canon_url(u)
            if c:
                seen.add(c)
    for batch in day.get("ai_picks") or []:
        for item in batch.get("items") or []:
            c = canon_url(item.get("url") or "")
            if c:
                seen.add(c)
    return seen


def normalize_item(raw: dict) -> dict | None:
    if not isinstance(raw, dict):
        return None
    url = canon_url(raw.get("url") or "")
    reason = str(raw.get("reason") or raw.get("summary") or "").strip()
    if not url or not reason:
        return None
    user, pid = status_parts(url)
    username = (raw.get("username") or raw.get("handle") or user or "").lstrip("@").strip()
    item = {"url": url, "username": username, "reason": reason}
    author = raw.get("author_name") or raw.get("name")
    if author:
        item["author_name"] = str(author).strip()
    if raw.get("id"):
        item["id"] = str(raw["id"])
    elif pid:
        item["id"] = pid

    def first_num(*keys):
        metrics = raw.get("public_metrics") if isinstance(raw.get("public_metrics"), dict) else {}
        for k in keys:
            if k in metrics and metrics[k] not in (None, ""):
                return int(metrics[k])
            if k in raw and raw[k] not in (None, ""):
                return int(raw[k])
        return None

    likes = first_num("like_count", "likes")
    reposts = first_num("repost_count", "retweet_count", "reposts")
    views = first_num("view_count", "views", "impression_count")
    if likes is not None:
        item["like_count"] = likes
    if reposts is not None:
        item["repost_count"] = reposts
    if views is not None:
        item["view_count"] = views
    return item



def write_dedup(path: str, day_date: str, seen: set[str]) -> None:
    """Keep a single-day record. Do not overwrite a different day's list (e.g. a backfill)."""
    current = load_json(path, {})
    if not isinstance(current, dict):
        current = {}
    if current.get("date") and current.get("date") != day_date and day_date != today_taipei():
        return
    dump_json(path, {"date": day_date, "urls": sorted(seen)})


def parse_args(argv=None):
    ap = argparse.ArgumentParser(description="Append a batch of AI viral picks to the day's data JSON")
    ap.add_argument("--picks", required=True, help="JSON file: a list of picks, or {\"items\": [...]}")
    ap.add_argument("--batch", required=True, help='Batch label, e.g. "14:40" or "過夜 23:00–08:00"')
    ap.add_argument("--kind", required=True, choices=("hourly", "overnight"))
    ap.add_argument("--date", help="YYYY-MM-DD (default: today in Asia/Taipei)")
    ap.add_argument("--data-dir", default=os.path.join(HERE, "data"))
    ap.add_argument("--dedup", default=os.path.join(HERE, "ai-picks-dedup.json"),
                    help="Dedup record of URLs already picked (reset when the date changes)")
    ap.add_argument("--no-rebuild", action="store_true", help="Update JSON only, do not run build.py")
    return ap.parse_args(argv)


def main(argv=None) -> int:
    args = parse_args(argv)
    day_date = args.date or today_taipei()
    if not re.fullmatch(r"\d{4}-\d{2}-\d{2}", day_date):
        sys.exit("--date must be YYYY-MM-DD")

    raw_items = load_picks_file(args.picks)
    incoming = []
    skipped_invalid = 0
    for raw in raw_items:
        item = normalize_item(raw)
        if item is None:
            skipped_invalid += 1
            continue
        incoming.append(item)
    if not incoming:
        print("no valid picks in input (each needs url + reason); nothing written", file=sys.stderr)
        return 2

    path = os.path.join(args.data_dir, f"{day_date}.json")
    created = not os.path.exists(path)
    day = load_json(path, None)
    if day is None:
        day = empty_day(day_date)
    else:
        day.setdefault("date", day_date)
        day.setdefault("ai_picks", [])

    dedup = load_json(args.dedup, {})
    if not isinstance(dedup, dict):
        dedup = {}
    seen = existing_urls(day, dedup, day_date)

    added, skipped_dupes = [], 0
    # Also dedupe within this batch.
    batch_seen: set[str] = set()
    for item in incoming:
        url = item["url"]
        if url in seen or url in batch_seen:
            skipped_dupes += 1
            continue
        batch_seen.add(url)
        seen.add(url)
        added.append(item)

    if added:
        batches = day.setdefault("ai_picks", [])
        target = next((b for b in batches if b.get("batch") == args.batch), None)
        if target is None:
            target = {"batch": args.batch, "kind": args.kind, "items": []}
            batches.append(target)
        else:
            if args.kind and not target.get("kind"):
                target["kind"] = args.kind
        target.setdefault("items", []).extend(added)
        dump_json(path, day)
        write_dedup(args.dedup, day_date, seen)
        action = "created" if created else "updated"
        print(f"{action} {path}: +{len(added)} in batch {args.batch!r} "
              f"(skipped {skipped_dupes} dupes, {skipped_invalid} invalid)")
    else:
        write_dedup(args.dedup, day_date, seen)
        print(f"no new picks for {day_date} (skipped {skipped_dupes} dupes, "
              f"{skipped_invalid} invalid); data file unchanged")

    if not args.no_rebuild:
        build = os.path.join(HERE, "build.py")
        subprocess.check_call([sys.executable, build, "--data", args.data_dir])
    return 0


if __name__ == "__main__":
    sys.exit(main())
