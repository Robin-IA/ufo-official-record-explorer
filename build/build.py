#!/usr/bin/env python3
"""Build The Official Record explorer from content/.

Reads content/story.md, sources.json, timeline.json, controversies.md,
glossary.html, about.html and bluebook-years.json, and writes the HTML pages
and data/*.json at the top of the repository. Python 3 and the markdown
package only.
"""
import hashlib
import html
import json
import re
from pathlib import Path

import markdown

ROOT = Path(__file__).resolve().parent.parent
C = ROOT / "content"

TITLE = "The Official Record: UFOs and the U.S. Government"
SHORT_TITLE = "The Official Record"
DESCRIPTION = ("The history of UFOs in the United States as the government recorded it, from the first "
               "flying saucer report in 1947 to today's UAP offices, told from Democracy's Library, the "
               "Wayback Machine and Internet Archive collections.")
CHECKED = "December 9&ndash;10, 2026"
FEEDBACK = "mailto:info@archive.org?subject=Democracy%27s%20Library%20Explorer"
CSP = ("default-src 'self'; img-src 'self' data:; style-src 'self'; script-src 'self'; "
       "connect-src 'self'; base-uri 'self'; form-action 'self'; object-src 'none'")

TAGS = {"DL": "Democracy's Library", "WB": "Wayback Machine", "IA": "Internet Archive"}
HELD = {"DL": "in Democracy's Library", "WB": "in the Wayback Machine", "IA": "elsewhere on archive.org"}

CHAPTER_YEARS = {1: (1947, 1952.99), 2: (1953, 1965.99), 3: (1966, 1969.99), 4: (1970, 2016.99), 5: (2017, 2026)}
CHAPTER_BLURB = {
    1: "The first flying saucer reports, the Air Force's Projects SIGN and GRUDGE, the start of Blue Book and the Washington radar sightings.",
    2: "The CIA's Robertson Panel, spy planes mistaken for saucers, and citizens pressing Congress for answers.",
    3: "The House hearing of 1966, the University of Colorado study, the Condon Report and the end of Project Blue Book.",
    4: "The records go to the National Archives, citizens sue for the files, Roswell is reopened and the agencies post their UFO records online.",
    5: "The Navy videos, new counts of unidentified aerial phenomena, new hearings, AARO and a records collection required by law.",
}

PAGES = (("index.html", "Home"), ("chapter-1.html", "The Story"), ("timeline.html", "Timeline"),
         ("controversies.html", "Controversies"), ("glossary.html", "Glossary"), ("search.html", "Search"),
         ("about.html", "About"))


def slug(text):
    t = re.sub(r"<[^>]+>", "", html.unescape(text)).lower()
    t = re.sub(r"[^a-z0-9]+", "-", t).strip("-")
    return t


def asset(name):
    digest = hashlib.sha256((ROOT / name).read_bytes()).hexdigest()[:8]
    return "%s?v=%s" % (name, digest)


SOURCES = json.loads((C / "sources.json").read_text())["sources"]


def cite_html(sid, qual=""):
    s = SOURCES[sid]
    tag = s["tag"]
    label = s["short"] + (", " + qual if qual else "")
    return ('<a class="cite" href="%s" title="%s"><span class="tag tag-%s">%s<span class="sr"> (%s)</span></span>'
            '<span class="cite-t">%s</span></a>'
            % (html.escape(s["url"], quote=True), html.escape(s["title"] + ", " + s["date"], quote=True),
               tag.lower(), tag, html.escape(TAGS[tag]), html.escape(label)))


def cites(text):
    def repl(m):
        return cite_html(m.group(1), m.group(2) or "")
    return re.sub(r"\[\[([\w-]+)(?:\|([^\]]+))?\]\]", repl, text)


def md(text):
    return cites(markdown.markdown(text, extensions=["extra", "smarty"]))


# ---------------------------------------------------------------- story
def story():
    body = (C / "story.md").read_text()
    parts = re.split(r"^## Chapter (\d)\. (.*)$", body, flags=re.M)
    chapters = []
    for i in range(1, len(parts), 3):
        n, title, text = int(parts[i]), parts[i + 1].strip(), parts[i + 2]
        secs = re.split(r"^### (.*)$", text, flags=re.M)
        sections = []
        for j in range(1, len(secs), 2):
            sections.append((secs[j].strip(), secs[j + 1].strip()))
        chapters.append((n, title, sections))
    return chapters


def section_page(n, k):
    return "chapter-%d.html" % n if k == 0 else "chapter-%d-%d.html" % (n, k + 1)


def _cited():
    body = (C / "story.md").read_text()
    parts = re.split(r"^## Chapter (\d)\. .*$", body, flags=re.M)
    out = {}
    for i in range(1, len(parts), 2):
        for sid in re.findall(r"\[\[([\w-]+)", parts[i + 1]):
            out.setdefault(sid, set()).add(int(parts[i]))
    return out


CITED = _cited()


def chapter_sources(n):
    return [k for k in SOURCES if n in CITED.get(k, ())]


# ---------------------------------------------------------------- frame
RADAR = """<svg class="radar" viewBox="0 0 600 600" aria-hidden="true" focusable="false">
  <defs><radialGradient id="rg" cx="50%" cy="50%" r="50%"><stop offset="0" stop-color="#2f8f6a" stop-opacity=".35"/><stop offset="1" stop-color="#2f8f6a" stop-opacity="0"/></radialGradient>
  <linearGradient id="sw" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="#7fe0b0" stop-opacity="0"/><stop offset="1" stop-color="#7fe0b0" stop-opacity=".45"/></linearGradient></defs>
  <circle cx="300" cy="300" r="290" fill="url(#rg)"/>
  <g fill="none" stroke="#7fe0b0" stroke-opacity=".28">
    <circle cx="300" cy="300" r="70"/><circle cx="300" cy="300" r="140"/><circle cx="300" cy="300" r="210"/><circle cx="300" cy="300" r="280"/>
    <path d="M300 10V590M10 300H590M95 95l410 410M505 95L95 505"/>
  </g>
  <path class="sweep" d="M300 300L300 20A280 280 0 0 1 498 102Z" fill="url(#sw)"/>
  <g fill="#bff5d9"><circle cx="402" cy="188" r="4"/><circle cx="230" cy="410" r="3"/><circle cx="455" cy="350" r="3.5"/><circle cx="180" cy="200" r="2.5"/></g>
</svg>"""


def logos():
    return """<div class="banner-logos">
      <a class="logo-ia" href="https://archive.org/"><img src="img/internet-archive.png" alt="Internet Archive" width="56" height="56"></a>
      <a class="logo-dl" href="https://archive.org/details/democracys-library"><img src="img/democracys-library-crop.png" alt="Democracy's Library" width="99" height="60"></a>
      <span class="banner-kicker">A Democracy's Library story from the Internet Archive</span>
    </div>"""


def head(title, here, h1, lede, extra="", big=False, file_no=None):
    nav = []
    for href, label in PAGES:
        cur = ' aria-current="page"' if href == here or (label == "The Story" and here.startswith("chapter-")) else ""
        nav.append('<a href="%s"%s>%s</a>' % (href, cur, label))
    stamp = '<p class="file-no">%s</p>' % file_no if file_no else ""
    return """<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<meta http-equiv="Content-Security-Policy" content="%s">
<title>%s</title>
<meta name="claude:search" content="An explorer of the history of UFOs in the United States as told in government records, from the first flying saucer reports of 1947 to today's UAP offices. Readers move through five chapters styled as case files, a timeline, a Project Blue Book chart and a filterable source list. Dark radar-screen banner over paper-and-typewriter pages. Also a digital exhibit or archival history site.">
<meta name="description" content="%s">
<link rel="icon" href="favicon.svg" type="image/svg+xml">
<link rel="stylesheet" href="%s">
</head>
<body>
<a class="skip" href="#main">Skip to content</a>
<header class="site">
<div class="bar">
  <div class="wrap">
    <a class="home" href="index.html">%s</a>
    <nav aria-label="Pages">%s</nav>
  </div>
</div>
<div class="banner%s">
  %s
  <div class="wrap banner-inner">
    %s
    %s
    <h1>%s</h1>
    <p class="lede">%s</p>
    %s
  </div>
</div>
</header>
""" % (CSP, html.escape(title), html.escape(DESCRIPTION, quote=True), asset("style.css"), SHORT_TITLE,
       "".join(nav), " big" if big else "", RADAR, logos(), stamp, html.escape(h1), lede, extra)


def foot(scripts=()):
    tags = "".join('<script src="%s"></script>\n' % asset(s) for s in scripts)
    return """<footer class="foot">
  <div class="wrap">
    <p>An experiment from Democracy's Library at the Internet Archive, told from government
      resources in <a href="https://archive.org/details/democracys-library">Democracy's Library</a>,
      government websites in the <a href="https://web.archive.org/">Wayback Machine</a> and
      <a href="https://archive.org/">Internet Archive</a> collections, with sources checked
      %s; not an official publication of any U.S. government agency. The history is AI-assisted;
      see <a href="about.html#how-it-was-made">how it was made</a>.</p>
    <p>Feedback? <a href="%s">Email us</a> at info@archive.org with the subject &ldquo;Democracy&rsquo;s Library Explorer&rdquo;.</p>
    <p class="a11y">Built to meet WCAG 2.2 Level AA accessibility.</p>
  </div>
</footer>
%s</body>
</html>
""" % (CHECKED, FEEDBACK, tags)


def legend():
    rows = "".join('<li><span class="tag tag-%s">%s</span> %s</li>' % (t.lower(), t, html.escape(n))
                   for t, n in TAGS.items())
    return '<ul class="legend">%s</ul>' % rows


def write(name, text):
    for m in re.finditer(r'(?:href|src)="([^"]+)"', text):
        u = html.unescape(m.group(1))
        ok = (u.startswith(("https://", "http://", "mailto:", "#")) or
              re.match(r"^[\w./-]+\.(html|css|js|png|svg|json)(\?[\w=&,.-]+)?(#[\w-]+)?$", u))
        if not ok:
            raise SystemExit("bad link in %s: %s" % (name, u))
    (ROOT / name).write_text(text)


# ---------------------------------------------------------------- pages
def chapter_nav(chapters, cur_n, cur_page):
    items = []
    for n, title, sections in chapters:
        secs = "".join('<li><a href="%s"%s>%s</a></li>' % (
            section_page(n, k), ' aria-current="page"' if section_page(n, k) == cur_page else "", html.escape(s))
            for k, (s, _) in enumerate(sections))
        items.append('<li><details%s><summary><span class="ch-n">File %d</span> %s</summary><ol>%s</ol></details></li>'
                     % (" open" if n == cur_n else "", n, html.escape(title), secs))
    return '<nav class="toc" aria-label="Chapters"><h2>Chapters</h2><ol class="ch-list">%s</ol></nav>' % "".join(items)


def build_chapters(chapters):
    passages = []
    flat = [(n, k) for n, _, secs in chapters for k in range(len(secs))]
    titles = {n: t for n, t, _ in chapters}
    secnames = {(n, k): s for n, _, secs in chapters for k, (s, _) in enumerate(secs)}
    for n, title, sections in chapters:
        y0, y1 = CHAPTER_YEARS[n]
        for k, (sname, text) in enumerate(sections):
            page = section_page(n, k)
            sid = slug(sname)
            body = md(text)
            pi = 0

            def pid(m):
                nonlocal pi
                pi += 1
                return '<p id="%s-p%d">' % (sid, pi)
            body = re.sub(r"<p>", pid, body)
            for m in re.finditer(r'<p id="([\w-]+)">(.*?)</p>', body, re.S):
                txt = re.sub(r'<span class="sr">.*?</span>', "", m.group(2))
                txt = re.sub(r'\s*<a class="cite".*?</a>', "", txt, flags=re.S)
                passages.append({"page": page, "id": m.group(1), "section": sname, "chapter": n,
                                 "text": html.unescape(re.sub(r"<[^>]+>", "", txt)).strip()})
            i = flat.index((n, k))
            prev_l = next_l = ""
            if i > 0:
                pn, pk = flat[i - 1]
                prev_l = '<a class="prev" href="%s"><span>Previous</span>%s</a>' % (section_page(pn, pk), html.escape(secnames[(pn, pk)]))
            if i < len(flat) - 1:
                nn, nk = flat[i + 1]
                next_l = '<a class="next" href="%s"><span>Next</span>%s</a>' % (section_page(nn, nk), html.escape(secnames[(nn, nk)]))
            h1 = "%s" % title
            lede = html.escape(CHAPTER_BLURB[n])
            file_no = "File %d &middot; %s&ndash;%s" % (n, int(y0), "today" if n == 5 else int(y1))
            nsrc = len(chapter_sources(n))
            page_html = head("%s · %s · %s" % (sname, title, SHORT_TITLE), page, h1, lede, file_no=file_no) + """<main id="main" class="wrap story">
<div class="story-grid">
%s
<article class="sheet">
<p class="sec-count">Part %d of %d in File %d</p>
<h2 id="%s">%s</h2>
%s
<nav class="prev-next" aria-label="Previous and next section">%s%s</nav>
</article>
<aside class="rail" aria-label="About this chapter">
  <h2>How to read the tags</h2>
  %s
  <p><a href="sources.html?chapter=%d">%d sources in File %d</a></p>
  <p><a href="timeline.html">See the timeline</a></p>
</aside>
</div>
</main>
""" % (chapter_nav(chapters, n, page), k + 1, len(sections), n, sid, html.escape(sname), body,
       prev_l, next_l, legend(), n, nsrc, n) + foot()
            write(page, page_html)
    return passages


def bluebook_chart(big=True):
    years = json.loads((C / "bluebook-years.json").read_text())
    ys = list(range(1945, 1970))
    vals = [years.get(str(y), 0) for y in ys]
    w, h, left, top, bottom = 760, 300, 46, 34, 40
    bw = (w - left - 10) / len(ys)
    mx = 1000
    bars = []
    for i, (y, v) in enumerate(zip(ys, vals)):
        x = left + i * bw
        bh = (h - top - bottom) * v / mx
        cls = "bar peak" if v in sorted(vals)[-3:] else "bar"
        bars.append('<rect class="%s" x="%.1f" y="%.1f" width="%.1f" height="%.1f"><title>%d: %d case files</title></rect>'
                    % (cls, x + 2, h - bottom - bh, bw - 4, bh, y, v))
        if y % 5 == 0:
            bars.append('<text class="ax" x="%.1f" y="%d" text-anchor="middle">%d</text>' % (x + bw / 2, h - bottom + 18, y))
    grid = "".join('<line class="grid" x1="%d" x2="%d" y1="%.1f" y2="%.1f"/><text class="ax" x="%d" y="%.1f" text-anchor="end">%d</text>'
                   % (left, w - 10, h - bottom - (h - top - bottom) * g / mx, h - bottom - (h - top - bottom) * g / mx,
                      left - 6, h - bottom - (h - top - bottom) * g / mx + 4, g) for g in (0, 250, 500, 750, 1000))

    def note(year, text, dy=0):
        i = ys.index(year)
        x = left + i * bw + bw / 2
        v = vals[i]
        yv = h - bottom - (h - top - bottom) * v / mx
        return ('<line class="lead" x1="%.1f" x2="%.1f" y1="%.1f" y2="%.1f"/><text class="note" x="%.1f" y="%.1f" text-anchor="middle">%s</text>'
                % (x, x, yv - 4, yv - 14 - dy, x, yv - 18 - dy, text))
    notes = note(1952, "1952: Washington radar") + note(1957, "1957: busiest year", 8) + note(1966, "1966: House hearing")
    svg = ('<svg class="bbchart" viewBox="0 0 %d %d" role="img" aria-labelledby="bb-t bb-d"><title id="bb-t">Project Blue Book case files on archive.org, by year, 1945 to 1969</title>'
           '<desc id="bb-d">Bars rise from 75 files in 1947 to 607 in 1952, peak at 953 in 1957, and rise again to 888 in 1966 before falling to 115 in 1969. Full figures in the table below.</desc>%s%s%s</svg>'
           % (w, h, grid, "".join(bars), notes))
    rows = "".join("<tr><th scope=\"row\">%d</th><td>%d</td></tr>" % (y, v) for y, v in zip(ys, vals) if v)
    table = ('<details class="data-table"><summary>Show the figures</summary><table><caption>Blue Book case files on archive.org by year in the title</caption>'
             '<thead><tr><th scope="col">Year</th><th scope="col">Case files</th></tr></thead><tbody>%s</tbody></table></details>' % rows)
    return svg + table, sum(vals)


def build_home(chapters):
    cards = []
    for n, title, sections in chapters:
        y0, y1 = CHAPTER_YEARS[n]
        secs = "".join('<li><a href="%s">%s</a></li>' % (section_page(n, k), html.escape(s)) for k, (s, _) in enumerate(sections))
        cnt = {t: sum(1 for k in chapter_sources(n) if SOURCES[k]["tag"] == t) for t in TAGS}
        tagline = " ".join('<span class="tag tag-%s">%s</span>&nbsp;%d' % (t.lower(), t, c) for t, c in cnt.items() if c)
        cards.append("""<section class="folder ch-%d" aria-labelledby="ch%d-h">
  <p class="folder-tab">File %d &middot; %s&ndash;%s</p>
  <h3 id="ch%d-h"><a href="chapter-%d.html">%s</a></h3>
  <p>%s</p>
  <ol class="folder-secs">%s</ol>
  <p class="folder-count">%s <a href="sources.html?chapter=%d">sources</a></p>
</section>""" % (n, n, n, int(y0), "today" if n == 5 else int(y1), n, n, html.escape(title), html.escape(CHAPTER_BLURB[n]), secs, tagline, n))
    chart, nfiles = bluebook_chart()
    total = {t: sum(1 for v in SOURCES.values() if v["tag"] == t) for t in TAGS}
    search = """<form class="search" action="search.html" role="search">
  <label for="q">Search the record</label>
  <div class="search-row"><input id="q" name="q" type="search" placeholder="Try Robertson, Condon, Roswell, FOIA" autocomplete="off"><button type="submit">Search</button></div>
</form>"""
    lede = ("From the first &ldquo;flying saucer&rdquo; report in 1947 to the Pentagon&rsquo;s UAP office, this is the history of UFOs "
            "in the United States as the government wrote it down: Air Force projects, CIA panels, congressional hearings, lawsuits and "
            "reports, told from %d sources in Democracy&rsquo;s Library, government websites in the Wayback Machine and the Internet Archive."
            % len(SOURCES))
    page = head(TITLE, "index.html", "The Official Record", lede, extra=search, big=True,
                file_no="UFOs and the U.S. Government &middot; 1947 to today") + """<main id="main" class="wrap home">
<section class="chart-panel" aria-labelledby="bb-h">
  <div class="chart-copy">
    <h2 id="bb-h">22 years of Air Force case files</h2>
    <p>The Air Force&rsquo;s Project Blue Book kept a file on each UFO report it received. %s of those files are on archive.org, one case to an item, each titled with the year, month and place. Counted by year, they come in waves.</p>
    <p class="fine">Counted December 9, 2026, from the titles in the <a href="https://archive.org/details/project-blue-book">project-blue-book</a> collection; 248 titles with no year are left out. The Air Force&rsquo;s own count was 12,618 sightings.</p>
  </div>
  <div class="chart-fig">%s</div>
</section>

<h2 class="files-h">The files</h2>
<div class="folders">
%s
</div>

<section class="holders" aria-labelledby="h-h">
  <h2 id="h-h">Where the sources are held</h2>
  <ul class="holder-list">%s</ul>
  <p>Every citation carries a tag. Democracy&rsquo;s Library and government websites preserved in the Wayback Machine come first; other Internet Archive copies fill the gaps.</p>
</section>

<div class="cards">
  <a class="card" href="timeline.html"><strong>Timeline</strong><span>Seventy-seven years in one view, in five lanes.</span></a>
  <a class="card" href="controversies.html"><strong>Controversies</strong><span>The arguments over the record, and where the sources disagree.</span></a>
  <a class="card" href="sources.html"><strong>All %d sources</strong><span>Filter by holder, file and word.</span></a>
</div>
</main>
""" % ("{:,}".format(nfiles + 248), chart, "\n".join(cards),
       "".join('<li><a href="sources.html?tag=%s"><span class="tag tag-%s">%s</span> %s <b>%d</b></a></li>' % (t, t.lower(), t, html.escape(TAGS[t]), total[t]) for t in TAGS),
       len(SOURCES)) + foot(["search.js"])
    write("index.html", page)


def build_sources():
    rows = []
    for k, s in sorted(SOURCES.items(), key=lambda kv: (kv[1]["chapter"], kv[1]["tag"], kv[1]["title"])):
        rows.append('<tr id="src-%s" data-tag="%s" data-chapter="%s"><td><span class="tag tag-%s">%s</span></td>'
                    '<td><a href="%s">%s</a><br><span class="meta">%s%s</span><br><span class="note">%s</span></td><td>File %s</td></tr>'
                    % (k, s["tag"], ",".join(str(c) for c in sorted(CITED.get(k, {s["chapter"]}))), s["tag"].lower(), s["tag"], html.escape(s["url"], quote=True),
                       html.escape(s["title"]), html.escape(s["date"]) + " &middot; " if s["date"] else "",
                       html.escape(s["holder"]), html.escape(s["note"]),
                       ", ".join(str(c) for c in sorted(CITED.get(k, {s["chapter"]})))))
    counts = {t: sum(1 for v in SOURCES.values() if v["tag"] == t) for t in TAGS}
    boxes = "".join('<label><input type="checkbox" name="tag" value="%s" checked> <span class="tag tag-%s">%s</span> %s (%d)</label>'
                    % (t, t.lower(), t, html.escape(TAGS[t]), counts[t]) for t in TAGS)
    opts = "".join('<option value="%d">File %d</option>' % (n, n) for n in CHAPTER_YEARS)
    page = head("Sources · " + SHORT_TITLE, "sources.html", "Sources",
                "All %d sources behind the story, with where each is held and what was read. Filters are kept in the address, for example <code>sources.html?tag=DL&amp;chapter=3</code>." % len(SOURCES)) + """<main id="main" class="wrap">
<form class="filters" id="filters">
  <fieldset><legend>Held in</legend>%s</fieldset>
  <div><label for="chapter">File</label> <select id="chapter" name="chapter"><option value="">All files</option>%s</select></div>
  <div><label for="fq">Word</label> <input id="fq" name="q" type="search"></div>
</form>
<p id="shown" aria-live="polite">Showing all %d sources.</p>
<table class="sources">
<caption class="sr">Sources with holder, description and file</caption>
<thead><tr><th scope="col">Held in</th><th scope="col">Source</th><th scope="col">File</th></tr></thead>
<tbody>%s</tbody></table>
</main>
""" % (boxes, opts, len(SOURCES), "\n".join(rows)) + foot(["app.js"])
    write("sources.html", page)


def build_timeline():
    titles_by_n = {n: t for n, t, _ in story()}
    tl = json.loads((C / "timeline.json").read_text())
    lanes = tl["lanes"]
    ev = tl["events"]
    x0, x1, w, lh, top, left = 1945, 2027, 1200, 56, 40, 150

    def X(t):
        return left + (w - left - 20) * (t - x0) / (x1 - x0)
    parts = []
    for n, (a, b) in CHAPTER_YEARS.items():
        parts.append('<rect class="era era-%d" x="%.1f" y="%d" width="%.1f" height="%d"/><text class="era-t" x="%.1f" y="%d">%s</text>'
                     % (n, X(a), top - 22, X(b + 0.01) - X(a), lh * len(lanes) + 22, X(a) + 4, top - 8, "File %d" % n if n != 3 else "3"))
    for i, ln in enumerate(lanes):
        y = top + i * lh + lh / 2
        parts.append('<line class="lane" x1="%d" x2="%d" y1="%.1f" y2="%.1f"/><text class="lane-t" x="%d" y="%.1f">%s</text>'
                     % (left, w - 20, y, y, 8, y + 4, html.escape(ln["label"])))
    for t in range(1950, 2030, 10):
        parts.append('<text class="ax" x="%.1f" y="%d" text-anchor="middle">%d</text>' % (X(t), top + lh * len(lanes) + 18, t))
    lane_i = {ln["id"]: i for i, ln in enumerate(lanes)}
    shapes = {"DL": "circle", "WB": "diamond", "IA": "square"}
    for e in ev:
        s = SOURCES[e["ref"]]
        x = X(e["when"])
        y = top + lane_i[e["lane"]] * lh + lh / 2
        tag = s["tag"]
        if tag == "DL":
            mark = '<circle cx="%.1f" cy="%.1f" r="7"/>' % (x, y)
        elif tag == "WB":
            mark = '<path d="M%.1f %.1fl8 8-8 8-8-8z"/>' % (x, y - 8)
        else:
            mark = '<rect x="%.1f" y="%.1f" width="13" height="13"/>' % (x - 6.5, y - 6.5)
        parts.append('<a href="%s" class="ev ev-%s" data-tag="%s"><title>%s: %s (%s)</title>%s</a>'
                     % (e["section"], tag.lower(), tag, html.escape(e["date"]), html.escape(e["text"]), TAGS[tag], mark))
    svg = ('<div class="tl-scroll"><svg class="timeline" viewBox="0 0 %d %d" role="group" aria-labelledby="tl-t"><title id="tl-t">Timeline of %d events, 1947 to 2024, in five lanes; the same events are listed below</title>%s</svg></div>'
           % (w, top + lh * len(lanes) + 30, len(ev), "".join(parts)))
    key = ('<ul class="legend shapes"><li><svg width="16" height="16" aria-hidden="true"><circle cx="8" cy="8" r="6" class="k-dl"/></svg> <span class="tag tag-dl">DL</span> Democracy&rsquo;s Library</li>'
           '<li><svg width="16" height="16" aria-hidden="true"><path d="M8 1l7 7-7 7-7-7z" class="k-wb"/></svg> <span class="tag tag-wb">WB</span> Wayback Machine</li>'
           '<li><svg width="16" height="16" aria-hidden="true"><rect x="2" y="2" width="12" height="12" class="k-ia"/></svg> <span class="tag tag-ia">IA</span> Internet Archive</li></ul>')
    items = []
    for n in CHAPTER_YEARS:
        nxt = CHAPTER_YEARS.get(n + 1, (9999,))[0]
        lst = [e for e in sorted(ev, key=lambda e: e["when"]) if CHAPTER_YEARS[n][0] <= e["when"] < nxt]
        li = "".join('<li><span class="tl-date">%s</span> <a href="%s">%s</a> %s</li>' % (html.escape(e["date"]), e["section"], html.escape(e["text"]), cite_html(e["ref"])) for e in lst)
        items.append('<h3>File %d &middot; %s</h3><ol class="tl-list">%s</ol>' % (n, html.escape(titles_by_n[n]), li))
    page = head("Timeline · " + SHORT_TITLE, "timeline.html", "Timeline",
                "%d events from the record in five lanes. Each mark&rsquo;s shape says where its source is held; select one to read it in the story." % len(ev)) + """<main id="main" class="wrap">
%s
%s
<h2>The events, in order</h2>
%s
</main>
""" % (key, svg, "\n".join(items)) + foot()
    write("timeline.html", page)


def simple_page(name, h1, lede, body, scripts=()):
    write(name, head("%s · %s" % (h1, SHORT_TITLE), name, h1, lede) +
          '<main id="main" class="wrap prose">\n%s\n</main>\n' % body + foot(scripts))


def build_search(passages):
    simple_page("search.html", "Search", "Search the five files, the timeline and the %d sources." % len(SOURCES),
                """<form class="search on-page" action="search.html" role="search">
  <label for="q">Search the record</label>
  <div class="search-row"><input id="q" name="q" type="search" autocomplete="off"><button type="submit">Search</button></div>
</form>
<div id="results" aria-live="polite"></div>
<noscript><p>Search needs JavaScript. Every chapter can be read from the <a href="index.html">home page</a>, and the <a href="sources.html">sources</a> are listed in full.</p></noscript>""",
                ["search.js"])


def main():
    (ROOT / "data").mkdir(exist_ok=True)
    chapters = story()
    passages = build_chapters(chapters)
    build_home(chapters)
    build_sources()
    build_timeline()
    build_search(passages)
    simple_page("glossary.html", "Glossary", "Names, programs and terms in the story.",
                (C / "glossary.html").read_text())
    simple_page("controversies.html", "Controversies",
                "The arguments over the official record, and the places where the sources disagree.",
                md((C / "controversies.md").read_text()))
    counts = {t: sum(1 for v in SOURCES.values() if v["tag"] == t) for t in TAGS}
    about = (C / "about.html").read_text().replace("{legend}", legend()).replace(
        "{counts}", "The story cites %d sources: %d in Democracy&rsquo;s Library, %d Wayback Machine captures and %d other Internet Archive items, counted December 10, 2026."
        % (len(SOURCES), counts["DL"], counts["WB"], counts["IA"]))
    simple_page("about.html", "About", "What this is, where the sources are held, and what is left out.", about)
    (ROOT / "data" / "passages.json").write_text(json.dumps(passages, ensure_ascii=False))
    (ROOT / "data" / "sources.json").write_text(json.dumps(
        [dict(id=k, **{f: v[f] for f in ("tag", "title", "short", "date", "url", "chapter")}) for k, v in SOURCES.items()], ensure_ascii=False))
    tl = json.loads((C / "timeline.json").read_text())
    (ROOT / "data" / "timeline.json").write_text(json.dumps(tl["events"], ensure_ascii=False))
    print("built: %d passages, %d sources" % (len(passages), len(SOURCES)))


if __name__ == "__main__":
    main()
