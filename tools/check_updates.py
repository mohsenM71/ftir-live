#!/usr/bin/env python3
"""Reports whether upstream data has changed since the repo's data was built. Changes nothing.

Usage: python3 tools/check_updates.py
Checks: refractiveindex.info-database HEAD vs db/optical.json source.commit.
Prints a short Markdown report. Exit code 0 = nothing new, 10 = update available.
"""
import json, os, subprocess, sys
ROOT = os.path.join(os.path.dirname(__file__), "..")
def load(p): return json.load(open(os.path.join(ROOT, p)))
opt = load("db/optical.json"); jv = load("db/jarvis_index.json"); core = load("db/core.json")
url = opt["source"]["url"]
try:
    head = subprocess.run(["git", "ls-remote", url, "HEAD"], capture_output=True, text=True, timeout=60, check=True).stdout.split()[0]
except Exception as e:
    head = None; err = str(e)
new = head is not None and head != opt["source"]["commit"]
print("# Data update check\n")
print(f"- Entries in core.json: {len(core.get('entries', core.get('peaks', [])))}")
print(f"- JARVIS index: {len(jv['materials'])} compounds (cannot be re-checked automatically; the figshare file needs a manual run of tools/convert_jarvis.py)")
if head is None: print(f"- refractiveindex.info: could not reach upstream ({err})")
elif new: print(f"- refractiveindex.info: NEW upstream commit {head[:8]} (built from {opt['source']['commit'][:8]}). Re-run tools/convert_rii.py on it, then tools/validate.py, and review the diff.")
else: print(f"- refractiveindex.info: up to date ({head[:8]})")
print("\nLiterature (peak positions) is not checked here: new entries are added by hand with a citation, see docs/UPDATES.md.")
sys.exit(10 if new else 0)
