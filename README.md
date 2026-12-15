# art365
show's the essential art guild's daily pic, along with other fun info so you can look at your phone less

## Adding artwork

1. Add the image to `images/`, named `N. Title by Artist, Year.jpg` (next free number; gaps are fine, ids just need to be unique). Irregular years like `c. 1835` or `17th century` are OK.
2. Commit and push to `main`.

A GitHub Action then regenerates `manifest.json`, appends new days to `schedule.json`, and refreshes `today.json`. It also runs daily at 00:10 UTC.

### How the schedule works
`schedule.json` maps each date to an artwork id and is **append-only**: existing dates are never recomputed, so adding images can't change past or already-scheduled days. New days are filled with the least-recently-shown piece (never-shown first), so every piece appears once before any repeats. The schedule is kept 60 days ahead.

- Override today: `python3 pick_daily.py --id 42` (or run the workflow manually).
- Change a future day: edit its entry in `schedule.json`.
- natureCube servers read `schedule.json` first (it covers any date, so the Action running late doesn't matter), then `today.json`.
