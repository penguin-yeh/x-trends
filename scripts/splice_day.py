#!/usr/bin/env python3
"""Render one day with build.py and splice it into an existing x-trends index.html,
keeping every older day already in the page (data JSON for old days may be missing).
Usage: splice_day.py SRC_DIR DAY_JSON SITE_DIR
Writes SITE_DIR/<date>.html and SITE_DIR/index.html. Replaces the day if it is already in the page."""
import importlib.util, json, re, sys, os

src, day_json, site = sys.argv[1:4]
spec = importlib.util.spec_from_file_location("xbuild", os.path.join(src, "build.py"))
b = importlib.util.module_from_spec(spec); spec.loader.exec_module(b)
b.ACCOUNTS = b.load_accounts()
# non-X sources get a neutral button label
_rt = b.render_topic
def render_topic(t, d):
    h = _rt(t, d)
    u = t.get("url") or ""
    if not re.match(r"https://(x|twitter)\.com/", u):
        h = h.replace("在 X 上查看 ↗", "查看來源 ↗")
    return h
b.render_topic = render_topic

d = json.load(open(day_json, encoding="utf-8"))
dt = d["date"]; label = d.get("label") or b.short_label(dt)
day_div, aside = b.render_day(d)
day_div = day_div.replace(" hidden>", ">", 1)
aside = aside.replace(" hidden>", ">", 1)

s = open(os.path.join(site, "index.html"), encoding="utf-8").read()
E = b.e
# drop an existing copy of this date (re-run of the same day)
def drop(s, start_pat, end_pat):
    m = re.search(start_pat, s)
    if not m: return s
    n = re.search(end_pat, s[m.end():])
    return s[:m.start()] + s[m.end() + n.start():]
s = drop(s, r'<div class="day" data-date="%s"' % re.escape(dt), r'<div class="day" data-date=|</main>')
s = drop(s, r'<aside class="right dayr" data-date="%s"' % re.escape(dt), r'<aside class="right dayr" data-date=|</div><script>')
s = s.replace(f'<option value="{dt}">{E(label)}</option>', "")
s = re.sub(r'<button class="navitem" type="button" data-date="%s">[^<]*</button>' % re.escape(dt), "", s)

# hide whatever day is visible now
s = re.sub(r'(<div class="day" data-date="[^"]+" data-title="[^"]*")>', r'\1 hidden>', s)
s = re.sub(r'(<aside class="right dayr" data-date="[^"]+")>', r'\1 hidden>', s)
s = s.replace(' hidden hidden>', ' hidden>')

i = s.find('<div class="day" data-date='); s = s[:i] + day_div + s[i:]
i = s.find('<aside class="right dayr" data-date='); s = s[:i] + aside + s[i:]
s = s.replace('<select id="sel" aria-label="選擇日期">', f'<select id="sel" aria-label="選擇日期"><option value="{E(dt)}">{E(label)}</option>', 1)
s = s.replace('<div class="datelist">', f'<div class="datelist"><button class="navitem" type="button" data-date="{E(dt)}">📅 {E(label)}</button>', 1)
s = re.sub(r'<title>X 熱門話題 · [^<]*</title>', f'<title>X 熱門話題 · {E(dt)}</title>', s, count=1)

for name in (f"{dt}.html", "index.html"):
    open(os.path.join(site, name), "w", encoding="utf-8").write(s)
print("days:", len(re.findall(r'<div class="day" data-date=', s)),
      "visible:", re.findall(r'<div class="day" data-date="([^"]+)" data-title="[^"]*">', s),
      "asides visible:", re.findall(r'<aside class="right dayr" data-date="([^"]+)">', s))
