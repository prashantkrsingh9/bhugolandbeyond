import os, sys, html, shutil
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from data import NET, UPSC, MAP, NOTES, COVERED
OUT = sys.argv[1]
YT = "https://www.youtube.com/@bhugolandbeyond"
NET_PDF = "https://ugcnetonline.in/NTA_All_R_Syllabus/80/Geography_English.pdf"
UPSC_URL = "https://www.upsc.gov.in/examinations/Civil%20Services%20%28Main%29%20Examination%2C%202026"
e = html.escape
upsc_sections = {sid:(paper,title,topics) for paper,secs in UPSC for sid,title,topics in secs}
rev = {}
for nid,(lvl,us,_) in MAP.items():
    for u in us: rev.setdefault(u,[]).append(nid)
net_by = {n[0]:n for n in NET}
n_net = sum(len(t) for *_,t in NET)
n_upsc = sum(len(t) for _,s in UPSC for *_,t in s)

def page(title, active, body, desc):
    nav = "".join(f'<a href="{h}"{" aria-current=\"page\"" if active==h else ""}>{l}</a>' for h,l in [("index.html","Home"),("current-affairs.html","Current affairs"),("maps.html","Maps"),("net.html","UGC NET"),("upsc.html","UPSC Optional")])
    return f'''<!doctype html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>{e(title)}</title><meta name="description" content="{e(desc)}">
<link rel="stylesheet" href="style.css"></head><body>
<header class="top"><div class="wrap bar">
<a class="brand" href="index.html"><span class="logo" aria-hidden="true">भ</span><span><b>Bhugol &amp; Beyond</b><small>by Prashant</small></span></a>
<nav>{nav}<a class="yt" href="{YT}" target="_blank" rel="noopener">YouTube</a></nav></div></header>
<main>{body}</main>
<footer><div class="wrap foot"><span>© 2026 Bhugol &amp; Beyond by Prashant</span>
<span>Syllabus summarised from the official <a href="{NET_PDF}" target="_blank" rel="noopener">UGC NET</a> and <a href="{UPSC_URL}" target="_blank" rel="noopener">UPSC</a> documents. Always check the latest official notice. Not connected with NTA or UPSC.</span></div></footer>
<script src="site.js"></script><script src="feed.js"></script></body></html>'''

def topics_ul(sid, ts):
    done = "".join(f'<li><a href="{h}"><b>{e(t)}</b></a><a class="ready" href="{h}">Read notes →</a></li>' for t,h in NOTES.get(sid,[]))
    return '<ul class="topics">' + done + "".join(f'<li><span>{e(t)}</span><span class="soon">Notes soon</span></li>' for t in ts if t not in COVERED.get(sid,[])) + '</ul>'

def ready_tag(sid):
    n = len(NOTES.get(sid,[]))
    return f'<span class="tag note-ready">{n} note{"s" if n>1 else ""} ready</span>' if n else ""

def lvl_class(l): return {"High":"hi","Partial":"pa","NET only":"no"}[l]

# NET page
parts=[]
for nid,num,title,ts in NET:
    lvl,us,note = MAP[nid]
    links = ", ".join(f'<a href="upsc.html#{u}">{e(upsc_sections[u][1])}</a>' for u in us) or "None"
    parts.append(f'''<details class="unit" id="{nid}"><summary><span class="num">{num}</span><span class="ut">{e(title)}</span><span class="tag {lvl_class(lvl)}">{"UPSC overlap: " if lvl!="NET only" else ""}{lvl}</span>{ready_tag(nid)}<span class="count">{len(ts)} topics</span></summary>
<div class="ubody"><p class="also"><b>Also in UPSC:</b> {links}</p><p class="note">{e(note)}</p>{topics_ul(nid,ts)}</div></details>''')
net_body=f'''<section class="wrap head"><p class="kicker">UGC NET / JRF · Geography (code 80)</p><h1>UGC NET Geography syllabus</h1>
<p class="lead">All 10 units, topic by topic. Each unit shows how much of it also appears in the UPSC Optional syllabus. Notes and videos are added topic by topic.</p>
<label class="search"><span>Search topics</span><input type="search" placeholder="e.g. Köppen, Weber, monsoon" data-filter></label>
<p class="tools"><button type="button" data-open>Open all</button><button type="button" data-close>Close all</button></p></section>
<section class="wrap list">{"".join(parts)}<p class="empty" hidden>No topic matches your search.</p></section>'''

# UPSC page
parts=[]
for paper,secs in UPSC:
    parts.append(f'<h2 class="paper">{e(paper)}</h2>')
    for sid,title,ts in secs:
        ns = rev.get(sid,[])
        links = ", ".join(f'<a href="net.html#{n}">{net_by[n][1]}: {e(net_by[n][2])}</a>' for n in ns) or "None"
        tag = '<span class="tag hi">Also in NET</span>' if ns else '<span class="tag no">UPSC only</span>'
        parts.append(f'''<details class="unit" id="{sid}"><summary><span class="ut">{e(title)}</span>{tag}{ready_tag(sid)}<span class="count">{len(ts)} topics</span></summary>
<div class="ubody"><p class="also"><b>Also in NET:</b> {links}</p>{topics_ul(sid,ts)}</div></details>''')
upsc_body=f'''<section class="wrap head"><p class="kicker">UPSC Civil Services Mains · Geography Optional</p><h1>UPSC Geography Optional syllabus</h1>
<p class="lead">Paper I (Physical and Human Geography) and Paper II (Geography of India), section by section, with links to the matching UGC NET units.</p>
<label class="search"><span>Search topics</span><input type="search" placeholder="e.g. coral reefs, SEZ, Rostow" data-filter></label>
<p class="tools"><button type="button" data-open>Open all</button><button type="button" data-close>Close all</button></p></section>
<section class="wrap list">{"".join(parts)}<p class="empty" hidden>No topic matches your search.</p></section>'''

# Home
rows = "".join(f'<tr><td><a href="net.html#{nid}">{num}: {e(t)}</a></td><td><span class="tag {lvl_class(MAP[nid][0])}">{MAP[nid][0]}</span></td><td>{", ".join(f"<a href=\"upsc.html#{u}\">{e(upsc_sections[u][1])}</a>" for u in MAP[nid][1]) or "—"}</td></tr>' for nid,num,t,_ in NET)
home=f'''<section class="hero"><div class="wrap herogrid"><div>
<p class="kicker">Geography for UGC NET and UPSC Optional</p>
<h1>Learn geography once. Use it for both exams.</h1>
<p class="lead">Clear notes and videos, topic by topic, mapped to the official UGC NET and UPSC Geography Optional syllabi. Most of the two syllabi overlap, so each note is marked for the exam it serves.</p>
<p class="ctas"><a class="btn" href="net.html">UGC NET syllabus</a><a class="btn ghost" href="upsc.html">UPSC Optional syllabus</a></p></div>
<div class="stats"><div><b>10</b><span>NET units</span></div><div><b>{n_net}</b><span>NET topics</span></div><div><b>20</b><span>UPSC sections</span></div><div><b>{n_upsc}</b><span>UPSC topics</span></div></div></div></section>
<section class="wrap block"><div class="sechead"><h2>Daily current affairs</h2><a href="current-affairs.html">All updates →</a></div><div class="calist" id="ca-home"><p class="feedmsg">Loading…</p></div></section>
<section class="wrap block"><div class="sechead"><h2>Maps</h2><a href="maps.html">All maps →</a></div><div class="mapgrid" id="maps-home"><p class="feedmsg">Loading…</p></div></section>
<section class="wrap block"><h2>How the two syllabi match</h2>
<p class="lead small">Each UGC NET unit and the UPSC sections that cover the same ground. Click any unit or section to see its topics.</p>
<div class="tablebox"><table><thead><tr><th>UGC NET unit</th><th>Overlap</th><th>Matching UPSC sections</th></tr></thead><tbody>{rows}</tbody></table></div>
<p class="legend"><span class="tag hi">High</span> mostly the same topics <span class="tag pa">Partial</span> some shared topics <span class="tag no">NET only</span> not in UPSC</p></section>
<section class="wrap block cards">
<a class="card cardlink" href="notes.html"><h3>Notes</h3><p>Short, exam-focused notes for each topic, with maps and diagrams. New topics added regularly.</p><span class="more">See all notes →</span></a>
<div class="card"><h3>Videos</h3><p>Every topic gets a video on the Bhugol &amp; Beyond YouTube channel.</p><a href="{YT}" target="_blank" rel="noopener">Visit the channel →</a></div>
<div class="card"><h3>Coming later</h3><p>Practice tests and other subjects, once the Geography notes are in place.</p></div></section>'''

os.makedirs(OUT, exist_ok=True)
D = os.path.dirname(os.path.abspath(__file__))
for f in ("style.css","site.js","feed.js"): shutil.copy(os.path.join(D,f), os.path.join(OUT,f))
open(os.path.join(OUT,"index.html"),"w").write(page("Bhugol & Beyond by Prashant · Geography for NET and UPSC","index.html",home,"Geography notes and videos for UGC NET and UPSC Optional, mapped to both syllabi."))
open(os.path.join(OUT,"net.html"),"w").write(page("UGC NET Geography syllabus · Bhugol & Beyond","net.html",net_body,"UGC NET Geography syllabus, all 10 units, with UPSC overlap."))
open(os.path.join(OUT,"upsc.html"),"w").write(page("UPSC Geography Optional syllabus · Bhugol & Beyond","upsc.html",upsc_body,"UPSC Geography Optional syllabus, Paper I and II, with UGC NET links."))

ca_body='''<section class="wrap head"><p class="kicker">Updated daily</p><h1>Daily current affairs</h1>
<p class="lead">The news that matters for UGC NET, UPSC and state PSC exams, with a line on why each item matters.</p>
<label class="search"><span>Search updates</span><input type="search" id="ca-search" placeholder="e.g. cyclone, Ramsar, monsoon"></label>
<div class="filters" id="ca-filter" aria-label="Filter by category"></div></section>
<section class="wrap list"><div class="calist" id="ca-page"><p class="feedmsg">Loading…</p></div></section>'''
maps_body='''<section class="wrap head"><p class="kicker">Maps for revision</p><h1>Maps</h1>
<p class="lead">Maps for places in the news and for syllabus topics. Tap a map to open it full size.</p></section>
<section class="wrap list"><div class="mapgrid" id="maps-page"><p class="feedmsg">Loading…</p></div></section>'''
open(os.path.join(OUT,"current-affairs.html"),"w").write(page("Daily current affairs · Bhugol & Beyond","current-affairs.html",ca_body,"Daily current affairs for UGC NET, UPSC and state PSC exams."))
open(os.path.join(OUT,"maps.html"),"w").write(page("Maps · Bhugol & Beyond","maps.html",maps_body,"Maps for places in the news and geography syllabus topics."))
# Notes index page: every published note once, in the order first listed in NOTES.
seen={}
for sid,items in NOTES.items():
    for t,h in items:
        ex = "UGC NET" if sid.startswith("n") else "UPSC Optional"
        seen.setdefault(h,[t,[]])
        if ex not in seen[h][1]: seen[h][1].append(ex)
items="".join(f'<li><a href="{h}"><b>{e(t)}</b></a><span class="ex">{" · ".join(ex)}</span><a class="ready" href="{h}">Read notes →</a></li>' for h,(t,ex) in seen.items())
notes_body=f'''<section class="wrap head"><p class="kicker">Geography notes</p><h1>Notes</h1>
<p class="lead">All published notes, topic by topic. Each note is marked for the exam it serves. To see what is coming next, open the <a href="net.html">UGC NET</a> or <a href="upsc.html">UPSC Optional</a> syllabus.</p></section>
<section class="wrap list"><h2 class="paper">Climatology</h2><ul class="topics notelist">{items}</ul></section>'''
open(os.path.join(OUT,"notes.html"),"w").write(page("Notes · Bhugol & Beyond","notes.html",notes_body,"All published Geography notes for UGC NET and UPSC Optional."))
print(n_net, n_upsc)
