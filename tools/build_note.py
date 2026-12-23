"""Wrap a note body (tools/notes_src/<slug>.html) in the site layout -> notes/<slug>.html.
Usage: python3 -I tools/build_note.py tools/notes_src/<slug>.html
Body file: first line '<!-- title: ... | desc: ... -->', then article HTML.
Add ' | section: net.html' after desc to list the note under UGC NET instead of Current affairs.
'<!-- svg: name -->' lines are replaced by tools/notes_src/<name>.svg."""
import os, re, sys, html
YT = "https://www.youtube.com/results?search_query=Bhugol+%26+Beyond"  # keep same as build.py

src = sys.argv[1]
root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
text = open(src, encoding="utf-8").read()
m = re.match(r"<!-- title: (.*?) \| desc: (.*?)(?: \| section: (\S+))? -->\n", text)
title, desc, section = m.group(1), m.group(2), m.group(3) or "current-affairs.html"
back = {"current-affairs.html": "All current affairs", "net.html": "UGC NET syllabus"}[section]
body = text[m.end():]
body = re.sub(r"<!-- svg: ([\w-]+) -->",
              lambda g: open(os.path.join(os.path.dirname(src), g.group(1) + ".svg"), encoding="utf-8").read(), body)
e = lambda s: html.escape(s, quote=True)
nav = "".join(f'<a href="../{h}"{" aria-current=\"page\"" if h==section else ""}>{l}</a>' for h,l in [("index.html","Home"),("current-affairs.html","Current affairs"),("maps.html","Maps"),("net.html","UGC NET"),("upsc.html","UPSC Optional")])
out = f'''<!doctype html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>{e(title)} · Bhugol &amp; Beyond</title><meta name="description" content="{e(desc)}">
<link rel="stylesheet" href="../style.css"></head><body>
<header class="top"><div class="wrap bar">
<a class="brand" href="../index.html"><span class="logo" aria-hidden="true">भ</span><span><b>Bhugol &amp; Beyond</b><small>by Prashant</small></span></a>
<nav>{nav}<a class="yt" href="{YT}" target="_blank" rel="noopener">YouTube</a></nav></div></header>
<main><article class="wrap note-page">
<p class="back"><a href="../{section}">← {back}</a></p>
{body}
</article></main>
<footer><div class="wrap foot"><span>© 2026 Bhugol &amp; Beyond by Prashant</span>
<span>Notes are for exam preparation. Always check the latest official sources. Not connected with NTA or UPSC.</span></div></footer>
</body></html>'''
slug = os.path.splitext(os.path.basename(src))[0]
dst = os.path.join(root, "notes", slug + ".html")
open(dst, "w", encoding="utf-8").write(out)
print(dst)
