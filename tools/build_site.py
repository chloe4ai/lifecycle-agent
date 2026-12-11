"""Build the GitHub Pages landing page from the case-study markdown.
Usage: python3 -I build_site.py <writeup.md> <out_index.html>
"""
import html, re, sys

src, out = sys.argv[1], sys.argv[2]
lines = open(src, encoding="utf-8").read().splitlines()

def inline(s):
    s = html.escape(s, quote=False)
    s = re.sub(r"\*\*([^*]+)\*\*", r"<strong>\1</strong>", s)
    s = re.sub(r"\*([^*]+)\*", r"<em>\1</em>", s)
    return s

def slug(t):
    t = re.sub(r"^\d+\.\s*", "", t)
    return re.sub(r"[^a-z0-9]+", "-", t.lower()).strip("-")

title, byline, body, nav = "", "", [], []
i = 0
while i < len(lines):
    l = lines[i]
    if l.startswith("# "):
        title = l[2:].strip(); i += 1; continue
    if l.startswith("**Chloe Tan**"):
        byline = inline(l); i += 1; continue
    if l.startswith("## "):
        h = l[3:].strip(); sid = slug(h)
        nav.append((sid, re.sub(r"^\d+\.\s*", "", h)))
        body.append(f'</section><section id="{sid}"><h2>{inline(h)}</h2>'); i += 1; continue
    if l.startswith("|"):
        rows = []
        while i < len(lines) and lines[i].startswith("|"):
            cells = [c.strip() for c in lines[i].strip().strip("|").split("|")]
            if not all(re.fullmatch(r":?-{3,}:?", c) for c in cells):
                rows.append(cells)
            i += 1
        head, *rest = rows
        t = '<div class="tbl"><table class="stack"><thead><tr>' + "".join(f"<th>{inline(c)}</th>" for c in head) + "</tr></thead><tbody>"
        for r in rest:
            t += "<tr>" + "".join(f'<td data-l="{html.escape(re.sub(r"[*]", "", head[k]))}">{inline(c)}</td>' for k, c in enumerate(r)) + "</tr>"
        body.append(t + "</tbody></table></div>"); continue
    if l.startswith("- ") or re.match(r"\d+\. ", l):
        ordered = not l.startswith("- ")
        tag = "ol" if ordered else "ul"; items = []
        while i < len(lines) and (lines[i].startswith("- ") if not ordered else re.match(r"\d+\. ", lines[i])):
            items.append(re.sub(r"^(- |\d+\. )", "", lines[i])); i += 1
        body.append(f"<{tag}>" + "".join(f"<li>{inline(x)}</li>" for x in items) + f"</{tag}>"); continue
    if l.strip():
        body.append(f"<p>{inline(l)}</p>")
    i += 1

article = "".join(body)
article = article.replace("</section>", "", 1) + "</section>"
navhtml = "".join(f'<a href="#{s}">{html.escape(t)}</a>' for s, t in nav)

steps = [("Employee or client admin", "asks in plain words"), ("Alfie", "understands, asks, explains"),
         ("Policy Engine", "versioned rules per market"), ("Risk router", "4 tiers by risk"),
         ("Approval or auto-complete", "client autonomy setting"), ("Payroll and audit log", "every step recorded")]
flow = "".join(f'<li class="{"law" if k in (2,3) else ""}"><b>{a}</b><span>{b}</span></li>' for k, (a, b) in enumerate(steps))

page = f"""<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Lifecycle Agent · Case study</title>
<meta name="description" content="Case study and clickable prototype: an AI agent for time, leave and expenses at a global employer of record. AI for language, rules for law.">
<link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Figtree:wght@400;600;800&display=swap" rel="stylesheet">
<style>
/* VOICE calm, exact product memo · IDEA a rule book that shows its working · PICTURE the request flow, rules highlighted
   COLOUR white, ink, one blue, one green for the law · TYPE Figtree 800 titles, Figtree body · LAYOUT hero + sticky contents + article */
:root{{color-scheme:light dark;--bg:light-dark(#ffffff,#0e1116);--ink:light-dark(#14202e,#e7edf5);--mut:light-dark(#5b6878,#9aa7b6);
--line:light-dark(#e3e8ef,#252c36);--blue:light-dark(#2f5bea,#7b9bff);--green:light-dark(#0f8a5f,#4fd1a0);--soft:light-dark(#f4f7fb,#151b23);--head:light-dark(#eef2fb,#1a2230)}}
*{{box-sizing:border-box;min-width:0}}
body{{margin:0;background:var(--bg);color:var(--ink);font:17px/1.6 Figtree,system-ui,sans-serif;overflow-x:clip}}
a{{color:var(--blue)}} html{{scroll-padding-top:24px;scroll-behavior:smooth}}
@media(prefers-reduced-motion:reduce){{html{{scroll-behavior:auto}}}}
.top{{display:flex;flex-wrap:wrap;gap:12px 20px;align-items:center;justify-content:space-between;padding:16px max(5vw,16px);border-bottom:1px solid var(--line)}}
.top b{{font-weight:800}} .top nav{{display:flex;flex-wrap:wrap;gap:6px 18px;font-size:15px}} .top nav a{{text-decoration:none}}
.hero{{padding:clamp(28px,5vw,64px) max(5vw,16px);background:var(--soft);border-bottom:1px solid var(--line)}}
.hero .in{{max-width:1180px;margin:0 auto;display:grid;grid-template-columns:minmax(0,1.1fr) minmax(0,1fr);gap:clamp(24px,4vw,56px);align-items:center}}
h1{{font-weight:800;font-size:clamp(32px,4.4vw,50px);line-height:1.05;margin:0 0 14px;text-wrap:balance}}
.by{{color:var(--mut);font-size:15px;margin:0 0 18px}}
.lead{{font-size:19px;margin:0 0 22px;max-width:60ch}}
.btns{{display:flex;flex-wrap:wrap;gap:10px}}
.btn{{display:inline-flex;align-items:center;min-height:44px;padding:0 18px;border-radius:10px;border:1px solid var(--blue);font-weight:600;text-decoration:none}}
.btn.p{{background:var(--blue);color:#fff}} .btn:focus-visible{{outline:3px solid var(--blue);outline-offset:2px}}
.flow{{list-style:none;margin:0;padding:0;display:grid;gap:10px;counter-reset:s}}
.flow li{{position:relative;background:var(--bg);border:1px solid var(--line);border-radius:12px;padding:12px 16px 12px 52px;box-shadow:0 1px 0 var(--line)}}
.flow li::before{{counter-increment:s;content:counter(s);position:absolute;left:14px;top:50%;translate:0 -50%;width:26px;height:26px;border-radius:50%;background:var(--head);display:grid;place-items:center;font-weight:800;font-size:14px}}
.flow li.law{{border-color:var(--green);background:light-dark(#effaf5,#10231c)}} .flow li.law::before{{background:var(--green);color:#fff}}
.flow b{{display:block}} .flow span{{color:var(--mut);font-size:15px}}
.cap{{font-size:14px;color:var(--mut);margin:10px 0 0}} .cap i{{color:var(--green);font-style:normal;font-weight:600}}
.wrap{{max-width:1180px;margin:0 auto;padding:clamp(24px,4vw,56px) max(5vw,16px);display:grid;grid-template-columns:220px minmax(0,1fr);gap:48px}}
.toc{{position:sticky;top:20px;align-self:start;display:grid;gap:6px;font-size:15px}}
.toc strong{{font-size:14px;color:var(--mut);font-weight:600;margin-bottom:4px}} .toc a{{text-decoration:none;color:var(--ink)}} .toc a:hover{{color:var(--blue)}}
article{{max-width:760px}}
article section{{padding-bottom:8px}}
h2{{font-weight:800;font-size:clamp(24px,2.6vw,30px);line-height:1.15;margin:40px 0 14px;text-wrap:balance}}
article section:first-child h2{{margin-top:0}}
article p,article li{{max-width:70ch}} li{{margin:4px 0}}
.tbl{{overflow-x:auto;margin:16px 0 22px}}
table{{border-collapse:collapse;width:100%;font-size:15px}}
th,td{{text-align:left;vertical-align:top;padding:9px 12px;border-bottom:1px solid var(--line)}}
thead th{{background:var(--head);font-weight:600}}
footer{{border-top:1px solid var(--line);padding:24px max(5vw,16px);color:var(--mut);font-size:14px}}
footer .in{{max-width:1180px;margin:0 auto}}
@media(max-width:900px){{.hero .in,.wrap{{grid-template-columns:minmax(0,1fr)}}.toc{{position:static;display:flex;flex-wrap:wrap;gap:6px 16px}}.toc strong{{width:100%}}}}
@media(max-width:600px){{table{{font-size:14px}}.stack thead{{display:none}}.stack tr{{display:grid;padding-block:10px;border-bottom:1px solid var(--line)}}
.stack td{{display:flow-root;border:0;padding:3px 0;padding-inline-start:8em}}.stack td::before{{content:attr(data-l);float:inline-start;width:7.5em;margin-inline-start:-8em;color:var(--mut);font-size:13px}}}}
</style></head><body>
<header class="top"><b>Lifecycle Agent</b>
<nav><a href="prototype/">Prototype</a><a href="https://github.com/chloe4ai/lifecycle-agent/blob/main/docs/technical-design.md">Technical design</a><a href="docs/Chloe_Tan_Pebl_Case_Study_Lifecycle_Time.pdf">PDF</a><a href="docs/Chloe_Tan_Pebl_Case_Study_Lifecycle_Time.docx">Word</a><a href="https://github.com/chloe4ai/lifecycle-agent">GitHub</a></nav></header>
<div class="hero"><div class="in">
<div><h1>{html.escape(title)}</h1><p class="by">{byline}</p>
<p class="lead">An AI agent that completes time-off, overtime and expense requests for employees in many countries. <strong>Alfie handles language; a versioned Policy Engine handles the law;</strong> requests are routed by risk, and each request type earns its autonomy in shadow mode.</p>
<div class="btns"><a class="btn p" href="prototype/">Open the clickable prototype</a><a class="btn" href="docs/Chloe_Tan_Pebl_Case_Study_Lifecycle_Time.pdf">Download the 5-page PDF</a><a class="btn" href="https://github.com/chloe4ai/lifecycle-agent/blob/main/docs/technical-design.md">Read the technical design</a></div></div>
<div><ol class="flow">{flow}</ol><p class="cap">How a request moves. <i>Green steps</i> are deterministic rules, never the language model.</p></div>
</div></div>
<div class="wrap"><nav class="toc"><strong>Contents</strong>{navhtml}</nav>
<article>{article}</article></div>
<footer><div class="in">Case study by Chloe Tan, December 2026. Names, clients and figures in the prototype are illustrative, and nothing here is legal advice. Targets in the write-up are assumptions to validate against real data.</div></footer>
</body></html>
"""
open(out, "w", encoding="utf-8").write(page)
print("built", len(nav), "sections")
