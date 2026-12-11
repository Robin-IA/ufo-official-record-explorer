# The Official Record: UFOs and the U.S. Government

**The history of UFOs in the United States as the government recorded it,
from the first "flying saucer" report in June 1947 to the National Archives'
UAP Records Collection, told from government resources in Democracy's
Library, government websites in the Wayback Machine and Internet Archive
collections, with every source labeled by where it is held.**

## What it does

- **Home** (`index.html`): a chart of the 10,764 Project Blue Book case files
  on archive.org by year, the five chapters ("files") with their sections and
  source counts, and a search box.
- **Files 1–5** (`chapter-N.html`, with each section on its own page such as
  `chapter-1-2.html`): Saucers in the Sky (1947–1952), Panels and Secrets
  (1953–1965), Congress Takes Notice (1966–1969), Opening the Files
  (1970–2016), From UFO to UAP (2017 to today). Every citation carries a
  holder tag: **DL** Democracy's Library, **WB** a Wayback Machine capture of a
  government website, **IA** the Internet Archive outside Democracy's Library.
- **Timeline** (`timeline.html`): 38 events in five lanes (sightings, Air
  Force and Defense, intelligence agencies, Congress and courts, records and
  release); each mark's shape and color say where its source is held. The
  same events follow as a list.
- **Sources** (`sources.html`): all 64 sources, filterable by holder, file and
  word, with what was read for each. Filters are kept in the URL, for example
  `sources.html?tag=DL&chapter=3`.
- **Controversies** (`controversies.html`): the arguments over the record,
  and where the sources disagree.
- **Glossary**, **Search** and **About** pages.

**Facts:**

- **Source of materials:** archive.org items in Democracy's Library (the
  CIA's 1997 history in *Studies in Intelligence*, the Congressional Record,
  *Commanders Digest*, *Air University Review*, ERIC, Supreme Court briefs,
  FBIS and JPRS), Wayback Machine captures of government websites, and other
  archive.org items (Project Blue Book case files, NARA films, the CIA Reading
  Room mirror, DTIC copies of the Condon Report and the Roswell reports).
- **Years covered:** 1947 to 2024.
- **Size:** 64 sources: 19 DL, 24 WB, 21 IA. Counted December 10, 2026.
- **Not included:** sightings except where a government record names them;
  popular culture (kept for a separate project); other countries' files except
  U.S. translations; AARO's Volume II. See the About page.

## How it was built

### The research

Sources were found and checked December 9–10, 2026, with archive.org
full-text search scoped to Democracy's Library
(`/services/search/beta/page_production/` with `page_target=democracys-library`),
`archive.org/advancedsearch.php`, the scrape API, the `archive.org/metadata`
API and the Wayback availability API (`archive.org/wayback/available`). A
source is labeled **DL** when its identifier matches Democracy's Library's
`search_collection` scope expression. Every archive.org identifier, and every
file inside a multi-volume item, was confirmed with the metadata API.

The Wayback CDX server and capture replay could not be reached from the build
environment, so Wayback captures were located with the availability API
(each returned status 200) and the documents were read on the live government
site or in another copy; `content/sources.json` says which for each source.
**Before publishing, open each WB link once to confirm the capture replays.**

### The code

- `content/` is the source of truth: `story.md` (the five chapters, with
  citations written `[[source-id]]`), `sources.json` (every source: tag,
  title, date, holder, URL, short label and a note on what was read),
  `timeline.json`, `controversies.md`, `glossary.html`, `about.html` and
  `bluebook-years.json` (case files per year, from item titles).
- `build/build.py` writes every page and `data/passages.json`,
  `data/sources.json` and `data/timeline.json` (for search). It refuses to
  write a page with a link that is not http(s), `mailto:`, an anchor or one of
  the explorer's own files. The Blue Book chart and the timeline are SVG drawn
  by the script, with text alternatives.
- `style.css`, `search.js` and `app.js` (the sources filters) are written by
  hand. Every page reads without JavaScript except Search.
- Palette: paper and ink, with the holder colors of the other Democracy's
  Library explorers (DL blue, WB amber, IA green); shapes and text labels carry
  the same information. The radar sweep stops for readers who prefer reduced
  motion.
- Content-Security-Policy allows only the site's own files.
- axe-core (WCAG 2.0/2.1/2.2 A and AA rules) reports no violations on the
  home, section, timeline, sources, search, glossary, controversies and about
  pages (December 10, 2026).

To rebuild after editing anything in `content/`:

```bash
pip3 install markdown
python3 build/build.py
python3 -m http.server 8000   # then open http://localhost:8000/
```

### Who built it

Robin Fay, Project Manager, Digital Collections, Democracy's Library, with
Claude (Claude Opus 5.5), December 2026. Robin chose the framing and the order
of preference for sources (Democracy's Library and government websites in the
Wayback Machine first); Claude did the searching, drafted the story and wrote
the code. The written history is AI-assisted and has not been reviewed by a
specialist.

Feedback? Email info@archive.org with the subject *Democracy's Library Explorer*.
