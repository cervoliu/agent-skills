#!/usr/bin/env python3
"""Fill the DAG navigation of every lesson page from a course manifest.

usage: python3 build_nav.py <course.json> [--check]

The manifest is the single source of truth: lesson ids, files, titles, prereqs (DAG edges)
and published artifact URLs. Each page carries two marker pairs that this script rewrites:
  <!--PREREQ-->...<!--/PREREQ-->   one line under the lede: 前置 links
  <!--DAGNAV-->...<!--/DAGNAV-->   footer: 前置 / 后续 / 课程图
--check validates the DAG (unknown ids, cycles) and the markers without writing.
"""
import html, json, os, re, sys


def load(path):
    with open(path, encoding="utf-8") as f:
        m = json.load(f)
    base = os.path.join(os.path.dirname(os.path.abspath(path)), m.get("dir", m["course"]))
    return m, base


def validate(m):
    ids = {l["id"] for l in m["lessons"]}
    errs = []
    for l in m["lessons"]:
        for p in l.get("prereqs", []):
            if p not in ids:
                errs.append(f"{l['id']}: unknown prereq {p}")
    # cycle check (DFS)
    graph = {l["id"]: l.get("prereqs", []) for l in m["lessons"]}
    state = {}

    def dfs(u, stack):
        state[u] = 1
        for v in graph.get(u, []):
            if state.get(v) == 1:
                errs.append("cycle: " + " -> ".join(stack + [u, v]))
            elif v in graph and not state.get(v):
                dfs(v, stack + [u])
        state[u] = 2

    for u in graph:
        if not state.get(u):
            dfs(u, [])
    return errs


def link(l):
    t = html.escape(l["title"])
    return f'<a href="{html.escape(l["url"])}">{t}</a>' if l.get("url") else f"<span>{t}</span>"


def main():
    if len(sys.argv) < 2:
        print(__doc__)
        sys.exit(2)
    check = "--check" in sys.argv
    m, base = load(sys.argv[1])
    errs = validate(m)
    by_id = {l["id"]: l for l in m["lessons"]}
    succ = {l["id"]: [] for l in m["lessons"]}
    for l in m["lessons"]:
        for p in l.get("prereqs", []):
            if p in succ:
                succ[p].append(l["id"])
    map_url = (m.get("map") or {}).get("url")
    for l in m["lessons"]:
        path = os.path.join(base, l["file"])
        if not os.path.exists(path):
            if l.get("status") != "planned":
                errs.append(f"{l['id']}: missing file {path}")
            continue
        src = open(path, encoding="utf-8").read()
        pre = [by_id[p] for p in l.get("prereqs", []) if p in by_id]
        nxt = [by_id[s] for s in succ[l["id"]]]
        sep = '<span aria-hidden="true">·</span>'
        prereq_line = ("前置：" + f" {sep} ".join(link(p) for p in pre)) if pre else ""
        rows = [
            f'<div class="row"><span class="lbl">前置</span>' + (" ".join(link(p) for p in pre) or '<span class="none">无，可以直接开始</span>') + "</div>",
            f'<div class="row"><span class="lbl">后续</span>' + (" ".join(link(s) for s in nxt) or '<span class="none">暂无</span>') + "</div>",
            f'<div class="row"><span class="lbl">课程图</span>' + (f'<a href="{html.escape(map_url)}">{html.escape(m["title"])}</a>' if map_url else f'<span>{html.escape(m["title"])}</span>') + "</div>",
        ]
        out = src
        for tag, body in (("PREREQ", prereq_line), ("DAGNAV", "".join(rows))):
            pat = re.compile(rf"<!--{tag}-->.*?<!--/{tag}-->", re.S)
            if not pat.search(out):
                errs.append(f"{l['id']}: missing <!--{tag}--> marker")
                continue
            out = pat.sub(lambda _: f"<!--{tag}-->{body}<!--/{tag}-->", out, count=1)
        if not check and out != src:
            open(path, "w", encoding="utf-8").write(out)
            print("updated", l["file"])
    if errs:
        print("\n".join("ERROR " + e for e in errs))
        sys.exit(1)
    print("ok:", len(m["lessons"]), "lessons,", sum(len(v) for v in succ.values()), "edges")


if __name__ == "__main__":
    main()
