#!/usr/bin/env python3
"""Publish today's artwork selection to today.json, from schedule.json.

schedule.json maps date -> artwork id and is APPEND-ONLY: once a date has
an entry it is never recomputed, so adding images to the collection can
never change past or already-scheduled days.

    python3 pick_daily.py            # extend schedule, write today.json
    python3 pick_daily.py --id 42    # curatorial override for today

Extending: dates after the last scheduled day are filled one at a time,
choosing the piece shown least recently (never-shown pieces first, ties
broken by a hash of the date, so the result is deterministic). Every
piece therefore appears once before any piece repeats. New images are
picked up automatically the next time the schedule is extended.

HORIZON_DAYS keeps the schedule filled this far ahead so devices that
cache schedule.json can run offline.
"""

import argparse
import hashlib
import json
from datetime import datetime, timedelta, timezone

HORIZON_DAYS = 60


def load(path):
    with open(path) as f:
        return json.load(f)


def tiebreak(date, art_id):
    return hashlib.sha256(f"{date}:{art_id}".encode()).hexdigest()


def extend(days, ids, start, through):
    """Fill every missing date from `start` to `through` (date objects).
    Dates before `start` are history and are never filled or changed."""
    last_shown = {}
    for d in sorted(days):
        last_shown[days[d]] = d
    cur = start
    while cur <= through:
        key = cur.isoformat()
        if key not in days:
            art_id = min(ids, key=lambda i: (last_shown.get(i, ""),
                                             tiebreak(key, i)))
            days[key] = art_id
            last_shown[art_id] = key
        cur += timedelta(days=1)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--id", type=int, default=None,
                        help="force a specific artwork id for today")
    args = parser.parse_args()

    images = load("manifest.json")["images"]
    by_id = {a["id"]: a for a in images}
    schedule = load("schedule.json")
    days = schedule["days"]

    now = datetime.now(timezone.utc)
    today = now.strftime("%Y-%m-%d")

    if args.id is not None:
        if args.id not in by_id:
            raise SystemExit(f"no artwork with id {args.id} in manifest")
        days[today] = args.id

    # A piece taken out of the collection frees its future days (today
    # on); they are refilled below. Past days stay as they were shown.
    for d in [d for d in days if d >= today and days[d] not in by_id]:
        print(f"{d}: #{days[d]} is no longer in the manifest, re-picking")
        del days[d]

    extend(days, list(by_id), now.date(),
           now.date() + timedelta(days=HORIZON_DAYS))

    artwork = by_id[days[today]]

    schedule["days"] = dict(sorted(days.items()))
    with open("schedule.json", "w") as f:
        json.dump(schedule, f, indent=1)
        f.write("\n")
    with open("today.json", "w") as f:
        json.dump({"date": today, "artwork": artwork}, f, indent=2)
        f.write("\n")

    print(f"{today}: #{artwork['id']} — {artwork['title']} "
          f"by {artwork['artist']} ({artwork['year']})")


if __name__ == "__main__":
    main()
