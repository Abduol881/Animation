#!/usr/bin/env bash
# Sets up everything the ricksclips stage needs, then proves it by rendering one second of the demo.
# Safe to run again. The sandbox file system resets between tasks, so run it at the start of every task.
#   bash shared/setup.sh
set -u
ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
STAGE="$ROOT/departments/4-render/stage"
BROWSER_DIR="$ROOT/.browser"          # holds the fallback Chromium package
log()  { echo "[setup] $*"; }
fail() { echo "[setup] FAILED: $*" >&2; exit 1; }

# 1. Tools that must already exist --------------------------------------------
for t in node npm python3 ffmpeg ffprobe; do
  command -v "$t" >/dev/null 2>&1 || fail "$t is not installed or not on PATH. Install it (apt, brew or the OS package manager) and run again."
done
log "node $(node --version), python $(python3 --version 2>&1 | cut -d' ' -f2), $(ffmpeg -version | head -1 | cut -d' ' -f1-3)"

# 2. Python packages ------------------------------------------------------------
if ! python3 -c "import numpy, PIL, scipy, cv2" 2>/dev/null; then
  log "installing python packages"
  pip install numpy pillow scipy opencv-python-headless -q --break-system-packages 2>/dev/null \
    || pip install numpy pillow scipy opencv-python-headless -q \
    || fail "pip could not install numpy pillow scipy opencv-python-headless"
fi

# 3. Node packages (three + playwright, versions pinned in package.json) --------
if [ ! -d "$STAGE/node_modules/three" ] || [ ! -d "$STAGE/node_modules/playwright" ]; then
  log "npm install"
  (cd "$STAGE" && npm install --no-audit --no-fund >/dev/null 2>&1) || fail "npm install failed in $STAGE"
fi

# 4. A browser the renderer can launch ----------------------------------------------
# render.mjs tries Playwright's Chromium first, then the 'chrome' channel (/opt/google/chrome/chrome on Linux).
have_playwright_chromium() { ls "$HOME"/.cache/ms-playwright/chromium-* >/dev/null 2>&1; }
have_wrapper()             { [ -x /opt/google/chrome/chrome ] && [ -x /tmp/chromium ]; }

if have_playwright_chromium; then
  log "Playwright Chromium already installed"
elif have_wrapper; then
  log "fallback Chromium already in place"
else
  log "trying the standard Playwright Chromium download (up to 120 s)"
  if (cd "$STAGE" && timeout 120 npx playwright install chromium >/dev/null 2>&1) && have_playwright_chromium; then
    log "Playwright Chromium installed"
  else
    log "standard download is blocked here (cdn.playwright.dev is not reachable): using the npm-bundled Chromium instead"
    mkdir -p "$BROWSER_DIR" && cd "$BROWSER_DIR" || fail "cannot create $BROWSER_DIR"
    [ -f package.json ] || npm init -y >/dev/null 2>&1
    [ -d node_modules/@sparticuz/chromium ] || npm install @sparticuz/chromium --no-audit --no-fund >/dev/null 2>&1 \
      || fail "could not npm install @sparticuz/chromium (is registry.npmjs.org reachable?)"
    # executablePath() unpacks the browser (~230 MB) and its libraries into /tmp
    node --input-type=module -e "import c from '@sparticuz/chromium'; console.log(await c.executablePath())" >/dev/null 2>&1 \
      || fail "could not unpack the bundled Chromium into /tmp"
    [ -x /tmp/chromium ] || fail "/tmp/chromium missing after unpack"
    mkdir -p /opt/google/chrome 2>/dev/null || fail "cannot create /opt/google/chrome (needs root). Run as root, or pass your own Chrome path to Playwright."
    cat > /opt/google/chrome/chrome <<'WRAP'
#!/bin/sh
# Wrapper so Playwright's 'chrome' channel finds the bundled Chromium, with software WebGL (no GPU in the sandbox)
export LD_LIBRARY_PATH=/tmp/al2023/lib:/tmp/swiftshader:${LD_LIBRARY_PATH:-}
exec /tmp/chromium --no-sandbox --disable-gpu-sandbox --use-gl=angle --use-angle=swiftshader --enable-unsafe-swiftshader --ignore-gpu-blocklist "$@"
WRAP
    chmod +x /opt/google/chrome/chrome
    log "fallback Chromium ready"
  fi
fi

# 5. Proof: render one second of the demo -------------------------------------------------
OUT="$(mktemp -d)/check.mp4"
log "test render: 1 s of the demo at quarter size"
(cd "$STAGE" && timeout 240 node render.mjs "$ROOT/examples/demo/short.json" "$OUT" --scale 0.25 --from 0 --to 1 >/tmp/ricksclips-setup.log 2>&1) \
  || { tail -15 /tmp/ricksclips-setup.log; fail "test render failed (log above, full log in /tmp/ricksclips-setup.log). See shared/SANDBOX.md > Troubleshooting."; }
FRAMES="$(ffprobe -v error -count_frames -select_streams v:0 -show_entries stream=nb_read_frames -of csv=p=0 "$OUT" 2>/dev/null)"
[ "${FRAMES:-0}" -ge 20 ] 2>/dev/null || fail "test render produced ${FRAMES:-0} frames, expected about 30"
log "test render ok: $FRAMES frames"
echo "SETUP OK"
