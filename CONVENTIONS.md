# Morning Brief Conventions

As of December 4, 2026, **Claude is the only publisher** of the morning brief. Mikey's Grok automation was retired (its last brief is 2026-12-03).

## Shul section: daily Pirkei Avot with a commentary line (added Dec 9, 2026)
Mikey asked for this after the brief's task prompt was written. Follow it every run, in the email HTML, the plain-text body and the website fragment, as if it were part of the prompt.

At the bottom of the first Shul section (Ayin L'Tzion), after the shul times, add one block with **one mishnah of Pirkei Avot** and **one or two sentences from a classic commentary** on it.

**Which mishnah:** one per brief day (Sun-Fri, Saturdays skipped), in order through all six chapters, then start again at 1:1. Thu Dec 10, 2026 is 1:1. Work it out with this, never by hand:
```
python3 -c "import datetime as d;L=[18,16,18,22,23,11];t=d.date.today();n=sum(1 for i in range((t-d.date(2026,12,10)).days) if (d.date(2026,12,10)+d.timedelta(i)).weekday()!=5)%108;c=0
while n>=L[c]:n-=L[c];c+=1
print(f'{c+1}:{n+1}')"
```

**Text:** copy it from Sefaria, never from memory:
- Mishnah: `https://www.sefaria.org/api/v3/texts/Pirkei_Avot.<ch>.<m>?version=english`
- Commentary: `https://www.sefaria.org/api/v3/texts/Bartenura_on_Pirkei_Avot.<ch>.<m>?version=english` (Bartenura). If Bartenura has no English for that mishnah, or it only restates the words, use `Rabbeinu_Yonah_on_Pirkei_Avot` instead.
Quote the mishnah word for word (a long one can be trimmed with "..."). Take one or two sentences from the commentary word for word, leaving out bracketed editor notes and bold heading words. Say which commentator it is.

**Look (website/email HTML):**
```
<p>📜 <b>Pirkei Avot 1:14</b><br><i>"If I am not for myself, who is for me? ..."</i> (Hillel)<br><span style="color:#666">Rabbeinu Yonah: "If I don't rebuke myself to be assiduous about the commandments, who is there to rebuke me and make me assiduous?"</span></p>
```
Plain text: `Pirkei Avot 1:14: "..." (Hillel). Rabbeinu Yonah: "..."`
If Sefaria can't be reached, leave the block out rather than guessing.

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
