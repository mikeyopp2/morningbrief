# Morning Brief Conventions

As of December 4, 2026, **Claude is the only publisher** of the morning brief. Mikey's Grok automation was retired (its last brief is 2026-12-03).

## Shul section: daily Rabbi Sacks quote and essay summary (added Dec 9, 2026; replaces the Pirkei Avot idea)
Mikey asked for this after the brief's task prompt was written. Follow it every run, in the email HTML, the plain-text body and the website fragment, as if it were part of the prompt. Do NOT add Pirkei Avot.

At the bottom of the first Shul section (Ayin L'Tzion), after the shul times, add one block:
1. **A quote** from one of Rabbi Jonathan Sacks' Covenant & Conversation essays on **this week's parsha** (the parsha read the coming Shabbat). Find the parsha on Hebcal, then the essays at `https://rabbisacks.org/covenant-conversation/<parsha>/` (spelled the site's way, e.g. `mikketz`, `vayigash`).
2. **A short summary paragraph** (3-4 sentences) of the key points of that same essay: the question it starts from, what it shows from the parsha, and its conclusion.

Rules:
- Copy the quote word for word from the essay page, never from memory. Write the summary only from the essay you actually read.
- Use a different essay each day of the week. Check the briefs already published this week in `briefs/` so you don't repeat one. If the parsha has too few essays, use a different quote from one already used.
- Link the essay title to its page.
- If rabbisacks.org can't be reached, leave the block out rather than guessing.

**Look (website/email HTML):**
```
<p>💡 <i>"To be a Jew is to be true to our faith while being a blessing to others regardless of their faith."</i><br>Rabbi Jonathan Sacks, <a href="https://rabbisacks.org/covenant-conversation/mikketz/the-universal-and-the-particular-2/">The Universal and the Particular</a> (Miketz)</p>
<p style="color:#555">Summary paragraph here.</p>
```
Plain text: `Rabbi Sacks (Miketz, "The Universal and the Particular"): "..."` then the summary on the next line.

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

### Shul: earliest tallis and tefillin (added Dec 21, 2026; changed from 11° to 12° at Mikey's request Dec 23, 2026)
In the first Shul section (Ayin L'Tzion), directly under today's shul times and above the Rabbi Sacks block, add today's earliest time for tallis and tefillin (misheyakir, sun 12° below the horizon, Thornhill). Get it by running `python3 zmanim.py YYYY-MM-DD` from the repo, and copy the line it prints. Don't take the time from a website, since sites use other angles, and don't change the 12°.
- HTML: `<p><b>Earliest tallis and tefillin:</b> 6:40am (12°)</p>`. Plain text: the printed line as is.
- On Yom Tov label it `Earliest tallis (no tefillin today):` with the same time. On Tisha B'Av leave the line out (tallis and tefillin are worn at Mincha).
- On Fridays show Friday's time only.
- If the script fails, leave the line out rather than guessing, and say so in the run's final summary.

### Weather: tomorrow and the next few days (added Dec 8, 2026)
After today's weather details, use the same Environment Canada page (it has a 7-day forecast) to add:
- `Tomorrow (<Weekday>): <conditions>, high <x>°C, low <y>°C`, plus chance and timing of rain/snow and any notable wind. On Fridays label it `Shabbat (Sat):`.
- One short line `Next days:` with the two days after tomorrow, e.g. `Thu: snow, high −1 · Fri: sun and cloud, high 2`.
If the multi-day forecast can't be fetched, write "Tomorrow's forecast unavailable" rather than guessing.
