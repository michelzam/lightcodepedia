#!/usr/bin/env bash
# LOCAL HARNESS ONLY — provision the offline test rig in one command.
# The sandbox reverts anything not committed between sessions, so this
# script is idempotent and cheap to re-run: it (1) fetches the CDN libs
# the engine needs (marked, js-yaml, AG Grid, MicroPython) into .libs/,
# (2) builds the site, (3) serves it on :8899. CI never uses this file.
set -e
REPO="$(cd "$(dirname "$0")/.." && pwd)"
LIBS="$REPO/.libs"
# pedia's behave, not the latest: 1.2.6 strips a docstring step's trailing colon,
# 1.3 keeps it — an unpinned rig matched steps pedia calls undefined (2026-10-16)
python3 -m behave --version 2>/dev/null | grep -q "behave 1.2.6" || pip install -q -r "$REPO/tests/requirements.txt" 2>/dev/null || true
mkdir -p "$LIBS"
grep -qx ".libs/" "$REPO/.git/info/exclude" 2>/dev/null || echo ".libs/" >> "$REPO/.git/info/exclude"
cd "$LIBS"
# extract-then-move, never `tar … -O`: BSD tar on macOS reads a trailing -O
# as a member name and fails "Not found in archive" (Michel's Mac, 2026-08-17)
[ -f marked.min.js ] || { npm pack marked@9 >/dev/null 2>&1 && tar xzf marked-9*.tgz package/marked.min.js && mv package/marked.min.js marked.min.js && rm -rf package marked-9*.tgz; }
[ -f js-yaml.min.js ] || { npm pack js-yaml@4 >/dev/null 2>&1 && tar xzf js-yaml-4*.tgz package/dist/js-yaml.min.js && mv package/dist/js-yaml.min.js js-yaml.min.js && rm -rf package js-yaml-4*.tgz; }
# the Python the site names (docs/_config.yml), never another: a rig on an older copy fetches it again
MPY_V="$(sed -n '/^micropython:/,/^[^ ]/s/^ *version: *"\(.*\)".*/\1/p' "$REPO/docs/_config.yml")"
grep -q "\"version\": \"$MPY_V\"" mpy/package.json 2>/dev/null || rm -rf mpy
[ -d mpy ] || { npm pack "@micropython/micropython-webassembly-pyscript@$MPY_V" >/dev/null 2>&1 && tar xzf micropython-*.tgz && mv package mpy && rm -f micropython-*.tgz; }
[ -f chart.umd.min.js ] || { npm pack chart.js@4 >/dev/null 2>&1 && tar xzf chart.js-4*.tgz package/dist/chart.umd.min.js && mv package/dist/chart.umd.min.js chart.umd.min.js && rm -rf package chart.js-4*.tgz; }
[ -f alasql.min.js ] || { npm pack alasql@4 >/dev/null 2>&1 && tar xzf alasql-4*.tgz package/dist/alasql.min.js && mv package/dist/alasql.min.js alasql.min.js && rm -rf package alasql-4*.tgz; }
[ -d aruco ] || { npm pack js-aruco2@2.0.0 >/dev/null 2>&1 && tar xzf js-aruco2-2*.tgz && mkdir -p aruco && mv package/src/cv.js package/src/aruco.js aruco/ && rm -rf package js-aruco2-2*.tgz; }
[ -d maplibre ] || { npm pack maplibre-gl@4 >/dev/null 2>&1 && tar xzf maplibre-gl-4*.tgz && mkdir -p maplibre && mv package/dist/maplibre-gl.js package/dist/maplibre-gl.css maplibre/ && rm -rf package maplibre-gl-4*.tgz; }
[ -d three ] || { npm pack three@0.170.0 >/dev/null 2>&1 && tar xzf three-0.170.0.tgz && mkdir -p three/build three/examples && mv package/build/three.module.js three/build/ && mv package/examples/jsm three/examples/jsm && rm -rf package three-0.170.0.tgz; }
[ -d ag ] || { npm pack ag-grid-community@31 >/dev/null 2>&1 && tar xzf ag-grid-community-31*.tgz && mv package ag && rm -f ag-grid-community-31*.tgz; }
[ -f axe.min.js ] || { npm pack axe-core@4.10.2 >/dev/null 2>&1 && tar xzf axe-core-4.10.2.tgz package/axe.min.js && mv package/axe.min.js axe.min.js && rm -rf package axe-core-4.10.2.tgz; }
[ -d mermaid ] || { npm pack mermaid@10.9.1 >/dev/null 2>&1 && tar xzf mermaid-10.9.1.tgz && mkdir -p mermaid && mv package/dist mermaid/dist && rm -rf package mermaid-10.9.1.tgz; }
[ -d prism ] || { npm pack prismjs@1 >/dev/null 2>&1 && tar xzf prismjs-1*.tgz package/components/prism-core.min.js package/components/prism-python.min.js && mkdir -p prism && mv package/components/*.js prism/ && rm -rf package prismjs-1*.tgz; }
cat > serve.py <<'PYEOF'
import http.server, os, socketserver
ROOT = "/tmp/site_build"
class H(http.server.SimpleHTTPRequestHandler):
    def __init__(self, *a, **k): super().__init__(*a, directory=ROOT, **k)
    def translate_path(self, path):
        p = super().translate_path(path.split("?")[0].split("#")[0])
        if os.path.isdir(p):
            idx = os.path.join(p, "index.html")
            if os.path.exists(idx): return idx
        if not os.path.exists(p) and not p.endswith(".html") and os.path.exists(p + ".html"):
            return p + ".html"
        return p
    def log_message(self, *a): pass
socketserver.TCPServer.allow_reuse_address = True
with socketserver.TCPServer(("127.0.0.1", 8899), H) as s:
    s.serve_forever()
PYEOF
[ -d /opt/rbenv/versions/3.3.6/bin ] && export PATH=/opt/rbenv/versions/3.3.6/bin:$PATH
cd "$REPO"
bundle check >/dev/null 2>&1 || bundle install --quiet
PAGES_REPO_NWO=michelzam/lightcodelab bundle exec jekyll build -s docs -d docs/_site 2>&1 | tail -1   || { echo "✗ jekyll build failed — try: bundle install, then re-run this script"; exit 1; }
rm -rf /tmp/site_build && cp -r docs/_site /tmp/site_build
pkill -f "\.libs/serve\.py" 2>/dev/null || true
sleep 1
nohup python3 "$LIBS/serve.py" < /dev/null > /dev/null 2>&1 &
for i in $(seq 1 10); do curl -s -o /dev/null http://127.0.0.1:8899/run.html && break; sleep 1; done
echo "rig up: $(curl -s -o /dev/null -w '%{http_code}' http://127.0.0.1:8899/run.html)"
echo "env: ARUCO_DIR=$LIBS/aruco MAPLIBRE_DIR=$LIBS/maplibre THREE_DIR=$LIBS/three MARKED_JS=$LIBS/marked.min.js JS_YAML=$LIBS/js-yaml.min.js MPY_DIR=$LIBS/mpy AG_GRID_DIR=$LIBS/ag CHART_JS=$LIBS/chart.umd.min.js ALASQL_JS=$LIBS/alasql.min.js PRISM_DIR=$LIBS/prism AXE_JS=$LIBS/axe.min.js MERMAID_DIR=$LIBS/mermaid"
