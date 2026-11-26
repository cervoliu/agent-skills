#!/usr/bin/env python3
"""Generate a course map page (the lesson DAG) from a course manifest.

usage: python3 build_map.py <course.json>
writes <course dir>/<map.file> (default index.html). Re-run after URLs change.
Layout: layers = longest path from a root; within a layer, order by barycenter of prereqs.
"""
import html, json, os, sys

CSS = r"""
:root{
  --bg:#f3f5f6; --panel:#ffffff; --ink:#1a1e23; --muted:#5a6570; --line:#d3dae0; --blue:#1b7aa0; --yellow:#a07400; --edge:#9aa7b2;
  --f-body:"Noto Sans SC", -apple-system, "PingFang SC", system-ui, sans-serif; --f-head:"Noto Serif SC","Songti SC",serif;
}
@media (prefers-color-scheme: dark){ :root:not([data-theme="light"]){ --bg:#101317; --panel:#171b21; --ink:#e7e5e0; --muted:#97a1ab; --line:#29303a; --blue:#58c4dd; --yellow:#f0d25a; --edge:#4a5561; color-scheme:dark } }
:root[data-theme="dark"]{ --bg:#101317; --panel:#171b21; --ink:#e7e5e0; --muted:#97a1ab; --line:#29303a; --blue:#58c4dd; --yellow:#f0d25a; --edge:#4a5561; color-scheme:dark }
body{background:var(--bg);color:var(--ink);font-family:var(--f-body);font-size:16px;line-height:1.7;
  padding-left:max(16px, env(safe-area-inset-left, 0px));padding-right:max(16px, env(safe-area-inset-right, 0px))}
main{max-width:1080px;margin:0 auto;padding-block:32px 80px}
h1{font-family:var(--f-head);font-weight:900;font-size:clamp(30px,5vw,44px);margin:0 0 8px;text-wrap:balance}
h2{font-family:var(--f-head);font-weight:600;font-size:22px;margin:40px 0 8px}
.lede{color:var(--muted);font-size:17px;max-width:720px}
.figure{overflow-x:auto;border:1px solid var(--line);border-radius:14px;background:var(--panel);padding:12px;margin:20px 0}
svg{display:block}
.edge{fill:none;stroke:var(--edge);stroke-width:1.6}
.arrow{fill:var(--edge)}
.node rect{fill:var(--panel);stroke:var(--line);stroke-width:1.2}
.node.done rect{stroke:var(--blue);stroke-width:1.8}
.node text{fill:var(--ink);font-family:var(--f-body);font-size:13px}
.node .sub{fill:var(--muted);font-size:10.5px}
a.node:hover rect,a.node:focus rect{fill:color-mix(in oklab, var(--blue) 12%, var(--panel))}
a.node:focus-visible{outline:none} a.node:focus-visible rect{stroke:var(--yellow);stroke-width:2.5}
.list{display:grid;gap:14px;max-width:760px}
.item{border-top:1px solid var(--line);padding-top:10px}
.item h3{margin:0;font-size:16px}
.item a{color:var(--blue)}
.item p{margin:4px 0;color:var(--muted);font-size:14px}
.item .pre{font-size:13px}
"""


def layers(lessons):
    by = {l["id"]: l for l in lessons}
    depth = {}

    def d(u):
        if u not in depth:
            ps = [p for p in by[u].get("prereqs", []) if p in by]
            depth[u] = 0 if not ps else 1 + max(d(p) for p in ps)
        return depth[u]

    for l in lessons:
        d(l["id"])
    L = {}
    for l in lessons:
        L.setdefault(depth[l["id"]], []).append(l["id"])
    order = [L[k] for k in sorted(L)]
    pos = {}
    for i, row in enumerate(order):
        if i > 0:
            def bary(u):
                ps = [pos[p] for p in by[u].get("prereqs", []) if p in pos]
                return sum(ps) / len(ps) if ps else 1e9
            row.sort(key=bary)
        for j, u in enumerate(row):
            pos[u] = j
    # backward sweep: order each earlier layer by the mean position of its successors (no successors -> last), then redo forward
    succ = {u: [l["id"] for l in lessons if u in l.get("prereqs", [])] for u in by}
    for _ in range(2):
        for i in range(len(order) - 2, -1, -1):
            def sbary(u):
                ss = [pos[s] for s in succ[u] if s in pos]
                return sum(ss) / len(ss) if ss else 1e9
            order[i].sort(key=sbary)
            for j, u in enumerate(order[i]):
                pos[u] = j
        for i in range(1, len(order)):
            order[i].sort(key=lambda u: (lambda ps: sum(ps) / len(ps) if ps else 1e9)([pos[p] for p in by[u].get("prereqs", []) if p in pos]))
            for j, u in enumerate(order[i]):
                pos[u] = j
    return order


def wrap(title, n=11):
    if len(title) <= n:
        return [title]
    for sep in (" 与 ", "与", " ", "（"):
        k = title.find(sep, 3)
        if 0 < k < len(title) - 2:
            a, b = title[:k], title[k:].strip()
            if sep.strip() == "与":
                a, b = title[:k].strip(), title[k:].strip()
            return [a.strip(), b]
    return [title[:n], title[n:]]


def main():
    path = sys.argv[1]
    m = json.load(open(path, encoding="utf-8"))
    lessons = m["lessons"]
    by = {l["id"]: l for l in lessons}
    order = layers(lessons)
    W, H, GX, GY, PAD = 176, 58, 22, 66, 16
    maxn = max(len(r) for r in order)
    width = PAD * 2 + maxn * W + (maxn - 1) * GX
    height = PAD * 2 + len(order) * H + (len(order) - 1) * GY
    xy = {}
    for i, row in enumerate(order):
        rw = len(row) * W + (len(row) - 1) * GX
        x0 = (width - rw) / 2
        for j, u in enumerate(row):
            xy[u] = (x0 + j * (W + GX), PAD + i * (H + GY))
    parts = [f'<svg viewBox="0 0 {width:.0f} {height:.0f}" width="{width:.0f}" height="{height:.0f}" role="img" aria-label="{html.escape(m["title"])} 的前置依赖图">',
             '<defs><marker id="ah" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse"><path class="arrow" d="M0,0 L10,5 L0,10 z"/></marker></defs>']
    for l in lessons:
        for p in l.get("prereqs", []):
            if p not in xy:
                continue
            (x1, y1), (x2, y2) = xy[p], xy[l["id"]]
            sx, sy, ex, ey = x1 + W / 2, y1 + H, x2 + W / 2, y2 - 2
            my = (sy + ey) / 2
            parts.append(f'<path class="edge" marker-end="url(#ah)" d="M{sx:.1f},{sy:.1f} C{sx:.1f},{my:.1f} {ex:.1f},{my:.1f} {ex:.1f},{ey:.1f}"/>')
    for l in lessons:
        x, y = xy[l["id"]]
        lines = wrap(l["title"])
        cls = "node done" if l.get("url") else "node"
        tspans = "".join(f'<tspan x="{x + W / 2:.1f}" dy="{0 if k == 0 else 16}">{html.escape(t)}</tspan>' for k, t in enumerate(lines))
        ty = y + H / 2 + (4 if len(lines) == 1 else -4)
        sub = "" if l.get("url") else f'<text class="sub" x="{x + W - 8:.1f}" y="{y + 13:.1f}" text-anchor="end">待发布</text>'
        inner = f'<rect x="{x:.1f}" y="{y:.1f}" width="{W}" height="{H}" rx="10"/><text x="{x + W / 2:.1f}" y="{ty:.1f}" text-anchor="middle">{tspans}</text>{sub}'
        if l.get("url"):
            parts.append(f'<a class="{cls}" href="{html.escape(l["url"])}"><title>{html.escape(l.get("blurb", ""))}</title>{inner}</a>')
        else:
            parts.append(f'<g class="{cls}"><title>{html.escape(l.get("blurb", ""))}</title>{inner}</g>')
    parts.append("</svg>")
    items = []
    for row in order:
        for u in row:
            l = by[u]
            t = html.escape(l["title"])
            head = f'<a href="{html.escape(l["url"])}">{t}</a>' if l.get("url") else t
            pre = "、".join(html.escape(by[p]["title"]) for p in l.get("prereqs", []) if p in by) or "无"
            items.append(f'<div class="item"><h3>{head}</h3><p>{html.escape(l.get("blurb", ""))}</p><p class="pre">前置：{pre}</p></div>')
    roots = sum(1 for l in lessons if not l.get("prereqs"))
    edges = sum(len(l.get("prereqs", [])) for l in lessons)
    doc = f"""<meta charset="utf-8">
<title>{html.escape(m["title"])}</title>
<meta name="claude:viewport-fit-sides" content="cover">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Noto+Sans+SC:wght@400;500;700&family=Noto+Serif+SC:wght@600;900&display=swap">
<style>{CSS}</style>
<main>
  <h1>{html.escape(m["title"])}</h1>
  <p class="lede">{len(lessons)} 节课，{edges} 条前置依赖，{roots} 个起点。箭头 A → B 表示 B 用到了 A 讲过的内容；每节课只讲一个机制。</p>
  <div class="figure">{"".join(parts)}</div>
  <h2>全部课程</h2>
  <div class="list">{"".join(items)}</div>
</main>
"""
    out = os.path.join(os.path.dirname(os.path.abspath(path)), m.get("dir", m["course"]), (m.get("map") or {}).get("file", "index.html"))
    os.makedirs(os.path.dirname(out), exist_ok=True)
    open(out, "w", encoding="utf-8").write(doc)
    print("wrote", out, f"({len(order)} layers, width {width:.0f}px)")


if __name__ == "__main__":
    main()
