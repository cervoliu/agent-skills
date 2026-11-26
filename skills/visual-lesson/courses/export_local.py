#!/usr/bin/env python3
"""Export a course as a local static site, for agents without an Artifact tool (Codex, Cursor).

usage: python3 export_local.py <course.json> [out_dir]

Copies every lesson page into out_dir (default: <course dir>/site/), fills the DAG
navigation with relative links between the copies, writes the course map as index.html,
and prepends a doctype + viewport meta so the pages render in standards mode
(KaTeX refuses to render in quirks mode). The manifest and the source pages are not modified.
Open <out_dir>/index.html in a browser, or serve it: python3 -m http.server -d <out_dir>.
"""
import json, os, shutil, subprocess, sys, tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
HEAD = '<!doctype html>\n<meta name="viewport" content="width=device-width, initial-scale=1">\n'


def main():
    if len(sys.argv) < 2:
        print(__doc__)
        sys.exit(2)
    mpath = os.path.abspath(sys.argv[1])
    m = json.load(open(mpath, encoding="utf-8"))
    src = os.path.join(os.path.dirname(mpath), m.get("dir", m["course"]))
    out = os.path.abspath(sys.argv[2]) if len(sys.argv) > 2 else os.path.join(src, "site")
    os.makedirs(out, exist_ok=True)

    map_file = (m.get("map") or {}).get("file", "index.html")
    for l in m["lessons"]:
        p = os.path.join(src, l["file"])
        if os.path.exists(p):
            shutil.copyfile(p, os.path.join(out, l["file"]))
            l["url"] = l["file"]          # relative link between local copies
        else:
            l.pop("url", None)
    m["dir"] = out                         # absolute: os.path.join keeps it
    m.setdefault("map", {})["file"] = map_file
    m["map"]["url"] = map_file

    with tempfile.NamedTemporaryFile("w", suffix=".json", delete=False, encoding="utf-8") as t:
        json.dump(m, t, ensure_ascii=False)
        tmp = t.name
    try:
        subprocess.run([sys.executable, os.path.join(HERE, "build_nav.py"), tmp], check=True)
        subprocess.run([sys.executable, os.path.join(HERE, "build_map.py"), tmp], check=True)
    finally:
        os.unlink(tmp)

    for name in os.listdir(out):
        if name.endswith(".html"):
            p = os.path.join(out, name)
            s = open(p, encoding="utf-8").read()
            if not s.lstrip().lower().startswith("<!doctype"):
                open(p, "w", encoding="utf-8").write(HEAD + s)
    print("site:", os.path.join(out, map_file))


if __name__ == "__main__":
    main()
