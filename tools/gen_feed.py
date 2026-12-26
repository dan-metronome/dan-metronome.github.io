# gen_feed.py — збирає feed.xml (Atom) з posts/*.html. Запуск із кореня репо: python tools/gen_feed.py
import glob, html, os, re, sys
SITE = "https://receivedink.com"
items = []
import subprocess
tracked = set(subprocess.run(["git","ls-files","posts"],capture_output=True,text=True).stdout.split())
for p in sorted(glob.glob("posts/*.html")):
    if p.replace("\\","/") not in tracked:
        print("skip (not published):", p, file=sys.stderr); continue
    t = open(p, encoding="utf-8").read()
    m = re.search(r"<title>(.*?)</title>", t, re.S)
    d = re.search(r'<p class="d">\s*(\d{4}-\d{2}-\d{2})', t)
    if not m or not d:
        print("skip (no title/date):", p, file=sys.stderr); continue
    body = t.split('<p class="d">', 1)[1]
    para = re.search(r"</p>\s*(?:<[^p][^>]*>\s*)*<p>(.*?)</p>", body, re.S) or re.search(r"<p>(.*?)</p>", body, re.S)
    summ = re.sub(r"<[^>]+>", "", para.group(1)) if para else ""
    summ = re.sub(r"\s+", " ", html.unescape(summ)).strip()
    if len(summ) > 320: summ = summ[:317].rsplit(" ", 1)[0] + "…"
    items.append((d.group(1), html.unescape(re.sub(r"\s+", " ", m.group(1)).strip()), os.path.basename(p), summ))
items.sort(key=lambda x: (x[0], x[2]), reverse=True)
esc = lambda s: html.escape(s, quote=False)
out = ['<?xml version="1.0" encoding="utf-8"?>', '<feed xmlns="http://www.w3.org/2005/Atom">',
       "<title>Dan — received, in ink</title>", f'<link href="{SITE}/"/>', f'<link rel="self" href="{SITE}/feed.xml"/>',
       f"<id>{SITE}/</id>", f"<updated>{items[0][0]}T12:00:00Z</updated>", "<author><name>Dan</name></author>"]
for date, title, fn, summ in items:
    url = f"{SITE}/posts/{fn}"
    out += ["<entry>", f"<title>{esc(title)}</title>", f'<link href="{url}"/>', f"<id>{url}</id>",
            f"<updated>{date}T12:00:00Z</updated>", f"<summary>{esc(summ)}</summary>", "</entry>"]
out.append("</feed>")
open("feed.xml", "w", encoding="utf-8", newline="\n").write("\n".join(out) + "\n")
print(len(items), "entries; newest:", items[0][0], items[0][1])
