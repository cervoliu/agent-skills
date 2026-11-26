#!/usr/bin/env python3
"""Generate the course map page (index.html) for the interconnect course from its manifest.

usage: python3 build_map.py [../interconnect.json]

Layers = longest path from a root; order inside a layer by strand, then barycenter of prereqs.
Nodes link to published URLs when the manifest has them.
"""
import html, json, os, sys

HERE = os.path.dirname(os.path.abspath(__file__))
MANIFEST = sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, "..", "interconnect.json")

# which strand each lesson belongs to (content classification shown as color and as list groups)
STRAND = {
    "verbs-queues": "rdma", "mr-keys": "rdma", "send-recv-write": "rdma", "rc-transport": "rdma",
    "gpudirect-rdma": "rdma", "ibgda": "rdma",
    "ib-credit": "net", "fat-tree-routing": "net", "rocev2-pfc": "net", "dcqcn": "net",
    "pcie-tlp": "bus", "nvlink-nvswitch": "bus", "cxl-coherence": "bus",
}
STRAND_INFO = [
    ("rdma", "RDMA 数据面", "队列、内存注册、传输语义，直到 GPU 自己发起通信"),
    ("net", "网络", "链路层流控、拓扑与路由、以太网上的无损与拥塞控制"),
    ("bus", "节点内互联", "PCIe 事务、NVLink/NVSwitch 带宽、CXL 一致性"),
]
STRAND_RANK = {"rdma": 0, "net": 1, "bus": 2}


def main():
    m = json.load(open(MANIFEST, encoding="utf-8"))
    L = m["lessons"]
    by = {l["id"]: l for l in L}
    layer = {}

    def depth(i):
        if i not in layer:
            ps = by[i].get("prereqs", [])
            layer[i] = 0 if not ps else 1 + max(depth(p) for p in ps)
        return layer[i]

    for l in L:
        depth(l["id"])
    nL = max(layer.values()) + 1
    cols = [[l["id"] for l in L if layer[l["id"]] == c] for c in range(nL)]
    pos = {}
    for c, col in enumerate(cols):
        def key(i):
            ps = by[i].get("prereqs", [])
            bc = sum(pos[p] for p in ps) / len(ps) if ps else 0
            return (STRAND_RANK[STRAND[i]], bc)
        col.sort(key=key)
        for r, i in enumerate(col):
            pos[i] = r

    W, H, GX, GY, PADX, PADY = 240, 64, 52, 22, 12, 16
    maxrows = max(len(c) for c in cols)
    width = PADX * 2 + nL * W + (nL - 1) * GX
    height = PADY * 2 + maxrows * H + (maxrows - 1) * GY
    xy = {}
    for c, col in enumerate(cols):
        off = (maxrows - len(col)) * (H + GY) / 2
        for r, i in enumerate(col):
            xy[i] = (PADX + c * (W + GX), PADY + off + r * (H + GY))

    edges = []
    for l in L:
        for p in l.get("prereqs", []):
            x1, y1 = xy[p]; x2, y2 = xy[l["id"]]
            sx, sy, tx, ty = x1 + W, y1 + H / 2, x2, y2 + H / 2
            mx = (sx + tx) / 2
            edges.append(f'<path class="e e-{STRAND[l["id"]]}" d="M{sx:.0f},{sy:.0f} C{mx:.0f},{sy:.0f} {mx:.0f},{ty:.0f} {tx - 6:.0f},{ty:.0f}" marker-end="url(#ah)"/>')

    def wrap(t, n=13):
        # split a Chinese title at its colon, else at n characters
        if "：" in t:
            a, b = t.split("：", 1)
            return [a, b]
        return [t[:n], t[n:]] if len(t) > n else [t]

    nodes = []
    for l in L:
        x, y = xy[l["id"]]
        lines = wrap(l["title"])
        t = "".join(f'<tspan x="{x + 12}" dy="{0 if k == 0 else 18}">{html.escape(s)}</tspan>' for k, s in enumerate(lines))
        ty = y + H / 2 + (5 if len(lines) == 1 else -4)
        body = (f'<rect x="{x}" y="{y}" width="{W}" height="{H}" rx="10"/>'
                f'<rect class="bar" x="{x}" y="{y}" width="5" height="{H}" rx="2"/>'
                f'<text class="t{" t2" if len(lines) > 1 else ""}" x="{x + 12}" y="{ty:.0f}">{t}</text>')
        cls = f'n n-{STRAND[l["id"]]}' + ("" if l.get("url") else " pending")
        if l.get("url"):
            nodes.append(f'<a href="{html.escape(l["url"])}" target="_blank" rel="noopener"><g class="{cls}"><title>{html.escape(l.get("blurb", ""))}</title>{body}</g></a>')
        else:
            nodes.append(f'<g class="{cls}"><title>{html.escape(l.get("blurb", ""))}</title>{body}</g>')

    svg = (f'<svg viewBox="0 0 {width:.0f} {height:.0f}" width="{width:.0f}" height="{height:.0f}" role="img" aria-label="课程前置依赖图">'
           '<defs><marker id="ah" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse">'
           '<path d="M0,0 L10,5 L0,10 z" class="ahp"/></marker></defs>' + "".join(edges) + "".join(nodes) + "</svg>")

    groups = []
    for sid, name, desc in STRAND_INFO:
        items = []
        for l in sorted([l for l in L if STRAND[l["id"]] == sid], key=lambda l: (layer[l["id"]], pos[l["id"]])):
            pre = "、".join(by[p]["title"].split("：")[0] for p in l.get("prereqs", [])) or "无"
            title = (f'<a href="{html.escape(l["url"])}" target="_blank" rel="noopener">{html.escape(l["title"])}</a>'
                     if l.get("url") else f'<span>{html.escape(l["title"])}</span>')
            items.append(f'<li><div class="lt">{title}</div><div class="lb">{html.escape(l.get("blurb", ""))}</div>'
                         f'<div class="lp">前置：{html.escape(pre)}</div></li>')
        groups.append(f'<section class="grp g-{sid}"><h2><span class="sw"></span>{name}</h2><p class="gd">{desc}</p><ol>{"".join(items)}</ol></section>')

    n_edges = sum(len(l.get("prereqs", [])) for l in L)
    page = TEMPLATE.replace("%SVG%", svg).replace("%GROUPS%", "".join(groups)) \
        .replace("%TITLE%", html.escape(m["title"])).replace("%N%", str(len(L))).replace("%E%", str(n_edges))
    out = os.path.join(HERE, (m.get("map") or {}).get("file", "index.html"))
    open(out, "w", encoding="utf-8").write(page)
    print("wrote", out, len(L), "lessons", n_edges, "edges")


TEMPLATE = """<meta charset="utf-8">
<title>互联课程图</title>
<meta name="claude:viewport-fit-sides" content="cover">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=JetBrains+Mono:wght@400;600&family=Noto+Sans+SC:wght@400;500;700&family=Noto+Serif+SC:wght@600;900&display=swap">
<style>
/* Layout: one column; the DAG scrolls horizontally inside its own box, the strand lists stack below.
   Strand colors: blue = RDMA 数据面, teal = 网络, yellow = 节点内互联 (same tokens as the lessons). */
:root{
  --bg:#f3f5f6; --panel:#ffffff; --stage:#e9eef1; --ink:#1a1e23; --muted:#5a6570; --line:#d3dae0;
  --blue:#1b7aa0; --yellow:#a07400; --teal:#0d7c66;
  --f-body:"Noto Sans SC", -apple-system, "PingFang SC", system-ui, sans-serif;
  --f-head:"Noto Serif SC", "Songti SC", serif;
  --f-mono:"JetBrains Mono", ui-monospace, Menlo, monospace;
}
@media (prefers-color-scheme: dark){ :root:not([data-theme="light"]){
  --bg:#101317; --panel:#171b21; --stage:#0b0e11; --ink:#e7e5e0; --muted:#97a1ab; --line:#29303a;
  --blue:#58c4dd; --yellow:#f0d25a; --teal:#5cd0b3; color-scheme:dark } }
:root[data-theme="dark"]{
  --bg:#101317; --panel:#171b21; --stage:#0b0e11; --ink:#e7e5e0; --muted:#97a1ab; --line:#29303a;
  --blue:#58c4dd; --yellow:#f0d25a; --teal:#5cd0b3; color-scheme:dark }
body{background:var(--bg);color:var(--ink);font-family:var(--f-body);font-size:16px;line-height:1.7;
  padding-left:max(16px, env(safe-area-inset-left, 0px));padding-right:max(16px, env(safe-area-inset-right, 0px))}
main{max-width:1080px;margin:0 auto;padding-block:24px 80px}
.kicker{font-size:12px;letter-spacing:.14em;text-transform:uppercase;color:var(--blue);margin:16px 0 4px}
h1{font-family:var(--f-head);font-weight:900;font-size:clamp(28px,5vw,42px);line-height:1.2;margin:0 0 10px;text-wrap:balance}
.lede{font-size:17px;color:var(--muted);max-width:720px;margin:0 0 6px}
.meta{font-family:var(--f-mono);font-size:12px;color:var(--muted);font-variant-numeric:tabular-nums}
.stage{background:var(--stage);border:1px solid var(--line);border-radius:14px;padding:14px;margin:22px 0;overflow-x:auto}
.stage svg{display:block;margin:0 auto;max-width:none}
.e{fill:none;stroke-width:1.6;opacity:.75}
.e-rdma{stroke:var(--blue)} .e-net{stroke:var(--teal)} .e-bus{stroke:var(--yellow)}
.ahp{fill:var(--muted)}
.n rect{fill:var(--panel);stroke:var(--line);stroke-width:1.2}
.n .bar{stroke:none}
.n-rdma .bar{fill:var(--blue)} .n-net .bar{fill:var(--teal)} .n-bus .bar{fill:var(--yellow)}
.n text{fill:var(--ink);font-family:var(--f-body);font-size:13.5px;font-weight:500}
.n.pending text{fill:var(--muted)}
a .n:hover rect{stroke:var(--ink);stroke-width:1.8}
a:focus-visible .n rect{stroke:var(--ink);stroke-width:2.4}
.legend{display:flex;flex-wrap:wrap;gap:6px 18px;font-size:13px;color:var(--muted);margin-top:8px}
.sw{display:inline-block;width:10px;height:10px;border-radius:2px;margin-right:6px;vertical-align:0}
.g-rdma .sw,.lg-rdma{background:var(--blue)} .g-net .sw,.lg-net{background:var(--teal)} .g-bus .sw,.lg-bus{background:var(--yellow)}
.legend i{display:inline-block;width:10px;height:10px;border-radius:2px;margin-right:6px}
.grps{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:20px;margin-top:8px}
@media (max-width:860px){.grps{grid-template-columns:minmax(0,1fr)}}
.grp h2{font-family:var(--f-head);font-weight:600;font-size:20px;margin:12px 0 2px}
.gd{font-size:14px;color:var(--muted);margin:0 0 8px}
.grp ol{list-style:none;margin:0;padding:0;display:grid;gap:10px}
.grp li{background:var(--panel);border:1px solid var(--line);border-radius:10px;padding:10px 12px;min-width:0}
.lt{font-weight:500}
.lt a{color:var(--ink);text-decoration-color:var(--line);text-underline-offset:3px}
.lt a:hover{text-decoration-color:var(--ink)}
.lt span{color:var(--muted)}
.lb{font-size:14px;color:var(--muted);margin-top:2px}
.lp{font-size:12px;color:var(--muted);margin-top:4px;font-family:var(--f-mono)}
a:focus-visible{outline:2px solid var(--blue);outline-offset:2px}
</style>
<main>
  <p class="kicker">课程图</p>
  <h1>%TITLE%</h1>
  <p class="lede">从网卡和应用怎样交接工作开始，经过链路层流控、拓扑路由与以太网上的拥塞控制，到 PCIe、NVLink、CXL 这些节点内的互联，最后让 GPU 线程自己驱动网卡。箭头 A → B 表示 B 用到了 A 讲的机制。</p>
  <p class="meta">%N% 课 · %E% 条前置边</p>
  <div class="stage">%SVG%</div>
  <div class="legend"><span><i class="lg-rdma"></i>RDMA 数据面</span><span><i class="lg-net"></i>网络</span><span><i class="lg-bus"></i>节点内互联</span></div>
  <div class="grps">%GROUPS%</div>
</main>
"""

if __name__ == "__main__":
    main()
