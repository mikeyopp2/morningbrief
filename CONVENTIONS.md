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

## Brief content rules (apply to the email and the website alike)
These were asked for by Mikey after the brief's task prompt was written. Follow them every run, in the email HTML, the plain-text body and the website fragment, as if they were part of the prompt.

### Weather: tomorrow and the next few days (added Dec 8, 2026)
After today's weather details, use the same Environment Canada page (it has a 7-day forecast) to add:
- `Tomorrow (<Weekday>): <conditions>, high <x>°C, low <y>°C`, plus chance and timing of rain/snow and any notable wind. On Fridays label it `Shabbat (Sat):`.
- One short line `Next days:` with the two days after tomorrow, e.g. `Thu: snow, high −1 · Fri: sun and cloud, high 2`.
If the multi-day forecast can't be fetched, write "Tomorrow's forecast unavailable" rather than guessing.
