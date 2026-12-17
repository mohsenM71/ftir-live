#!/usr/bin/env python3
"""Checks db/*.json against the FTIR Live rules. Exit code 1 on any error."""
import json, os, sys, collections
D = os.path.join(os.path.dirname(__file__), "..", "db")
core = json.load(open(os.path.join(D, "core.json")))["peaks"]
src = json.load(open(os.path.join(D, "sources.json")))["sources"]
VIB = {"sym_stretch","asym_stretch","stretch","bend","scissor","rock","wag","twist","lattice","torsion","other"}
PHASE = {"gas","liquid","solution","solid","film","free_ion","unknown"}
LABEL = {"measured","calculated","estimated"}
CONF = {"high","medium","low"}
ACT = {"yes","no","unknown"}
CLS = {"strong","medium","weak","unknown"}
REQ = ["id","species","name","formula","elements","bond","vibration","mode","pos","width","strength","ir_active","plot","phase","coordination","conditions","source","label","confidence","notes"]
err = []
ids = collections.Counter(p.get("id") for p in core)
keys = collections.Counter()
for p in core:
    i = p.get("id")
    for k in REQ:
        if k not in p: err.append(f"{i}: missing {k}")
    if ids[i] > 1: err.append(f"{i}: duplicate id")
    if p["vibration"] not in VIB: err.append(f"{i}: bad vibration")
    if p["phase"] not in PHASE: err.append(f"{i}: bad phase")
    if p["label"] not in LABEL: err.append(f"{i}: bad label")
    if p["confidence"] not in CONF: err.append(f"{i}: bad confidence")
    if p["ir_active"] not in ACT: err.append(f"{i}: bad ir_active")
    if p["strength"]["cls"] not in CLS: err.append(f"{i}: bad strength class")
    if p["strength"]["rel"] is not None and not p["strength"]["quantitative"]: err.append(f"{i}: numeric strength not marked quantitative")
    if p["width"].get("cls") not in (None,"broad"): err.append(f"{i}: bad width class")
    if p["source"]["key"] not in src: err.append(f"{i}: unknown source key")
    if p["ir_active"] != "yes" and p["plot"]: err.append(f"{i}: IR-inactive or unknown mode must not be plotted")
    pos = p["pos"]
    if not pos and p["ir_active"] != "no": err.append(f"{i}: no position")
    if "min" in pos and "max" in pos and pos["min"] > pos["max"]: err.append(f"{i}: min > max")
    if p["plot"] and not pos: err.append(f"{i}: plotted without position")
    k = (p["species"], p["bond"], p["vibration"], p["mode"], json.dumps(pos, sort_keys=True), p["source"]["key"])
    keys[k] += 1
for k, n in keys.items():
    if n > 1: err.append(f"duplicate entry {k}")
for k, s in src.items():
    for f in ("ref","url","license"):
        if not s.get(f): err.append(f"source {k}: missing {f}")
# links.json: species ids must exist
links = json.load(open(os.path.join(D, "links.json")))
sp_ids = {p["species"] for p in core}
for k in links["species"]:
    if k not in sp_ids: err.append(f"links.json: unknown species {k}")
for k, v in links["species"].items():
    for l in v:
        if not l["url"].startswith("https://"): err.append(f"links.json: {k}: url not https")
# optical.json: arrays aligned, wavenumber ascending, CC0 stated
opt_path = os.path.join(D, "optical.json")
if os.path.exists(opt_path):
    opt = json.load(open(opt_path)); seen = set()
    if "CC0" not in opt["source"]["license"]: err.append("optical.json: licence not CC0")
    for m in opt["materials"]:
        if m["id"] in seen: err.append(f"optical {m['id']}: duplicate")
        seen.add(m["id"])
        n = len(m["wavenumber"])
        if not (len(m["n"]) == n == len(m["k"])): err.append(f"optical {m['id']}: array lengths differ")
        if any(b <= a for a, b in zip(m["wavenumber"], m["wavenumber"][1:])): err.append(f"optical {m['id']}: wavenumber not ascending")
        if any(v is None or v <= 0 for v in m["n"]): err.append(f"optical {m['id']}: bad n")
        if not m.get("ref"): err.append(f"optical {m['id']}: no reference")
    print(len(opt["materials"]), "optical pages checked")
print(len(core), "peaks,", len(src), "sources,", len(err), "errors")
for e in err: print(" -", e)
sys.exit(1 if err else 0)
