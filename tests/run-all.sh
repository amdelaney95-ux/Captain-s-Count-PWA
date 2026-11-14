#!/usr/bin/env bash
# Syntax-checks the service worker and manifest, then runs the browser test.
set -e
cd "$(dirname "$0")/.."
node --check sw.js && echo "sw.js syntax ok"
node -e "JSON.parse(require('fs').readFileSync('manifest.webmanifest','utf8')); console.log('manifest ok')"
if python3 -c "import playwright" 2>/dev/null; then python3 tests/e2e.py; else echo "e2e SKIPPED (pip install playwright && playwright install chromium)"; fi
