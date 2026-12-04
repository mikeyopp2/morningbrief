# Morning Brief Conventions

As of December 4, 2026, **Claude is the only publisher** of the morning brief. Mikey's Grok automation was retired (its last brief is 2026-12-03).

## Filenames
- Claude publishes each day's brief to `briefs/YYYY-MM-DD-claude.html`, using `build.py`.
- Old `briefs/YYYY-MM-DD-grok.html` files are kept as history. Never edit, rename or delete them, and never write a new `-grok` file.
- Old plain `briefs/YYYY-MM-DD.html` files (from before Nov 25, 2026) are also kept as history.

## index.html
`index.html` is the front page of the site. It shows **today's brief in full**, with the date at the top and links to Today and Archive.
`build.py` rewrites it every time it publishes today's brief. Re-publishing an older day does not change it.

## archive.html
Lists every day, newest first. Each day links to its brief ("Brief"), and days that also have an old Grok brief link to it as "Grok (old)".

## Files Claude may change when publishing
`briefs/<today>-claude.html`, `index.html`, `archive.html`, and `data/altzy_week.json` when the shul-times cache changes.
Never touch `data/bayt_today.json`, `data/scores.json`, `scripts/` or `.github/` (they belong to the morning data GitHub Action).
