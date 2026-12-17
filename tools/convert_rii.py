#!/usr/bin/env python3
"""Converts refractiveindex.info optical constants (CC0) to db/optical.json.

Usage:  python3 tools/convert_rii.py <path to refractiveindex.info-database/database/data> [commit]
Keeps only the part of each page that lies between 2.5 and 200 micrometres (4000 to 50 cm-1).
Supported data types: tabulated nk, tabulated n (+ tabulated k), formula 1, formula 2.
Pages with only other types, or with no data in the IR window, are listed under "skipped" and not converted.
Requires PyYAML.
"""
import json, os, re, sys, math
import yaml
LO_UM, HI_UM = 2.5, 200.0
MAXPTS = 300
MATERIALS = ["main/" + m for m in ("Si", "SiO2", "Si3N4", "Ge", "C", "Al2O3", "CaF2", "ZnSe", "ZnS", "KBr", "MgF2", "BaF2", "TiO2", "ZnO", "HfO2", "Au")] + ["other/mixed crystals/In2O3-SnO2"]
root = sys.argv[1]; commit = sys.argv[2] if len(sys.argv) > 2 else "unknown"
out_path = os.path.join(os.path.dirname(__file__), "..", "db", "optical.json")

def clean(t):
    t = re.sub(r"<[^>]+>", "", t or "")
    return re.sub(r"\s+", " ", t).strip()
def rows(txt):
    r = []
    for ln in txt.strip().splitlines():
        p = ln.split()
        if p: r.append([float(x) for x in p])
    return r
def interp(xs, ys, x):
    if x < xs[0] or x > xs[-1]: return None
    lo, hi = 0, len(xs) - 1
    while hi - lo > 1:
        m = (lo + hi) // 2
        if xs[m] <= x: lo = m
        else: hi = m
    if xs[hi] == xs[lo]: return ys[lo]
    return ys[lo] + (ys[hi] - ys[lo]) * (x - xs[lo]) / (xs[hi] - xs[lo])
def sellmeier(kind, c, lam):
    n2 = 1 + c[0]
    for i in range(1, len(c) - 1, 2):
        d = c[i + 1] ** 2 if kind == 1 else c[i + 1]
        n2 += c[i] * lam * lam / (lam * lam - d)
    return math.sqrt(n2) if n2 > 0 else None

materials, skipped = [], []
for rel in MATERIALS:
    mat = os.path.basename(rel)
    d = os.path.join(root, rel, "nk")
    if not os.path.isdir(d): skipped.append(dict(id=mat, why="folder not in the checkout")); continue
    for fn in sorted(os.listdir(d)):
        if not fn.endswith(".yml"): continue
        pid = f"{mat}/{fn[:-4]}"
        y = yaml.safe_load(open(os.path.join(d, fn), encoding="utf-8"))
        data = y["DATA"]; types = [x["type"] for x in data]
        lam, n, k = [], [], []
        kind = None
        try:
            if "tabulated nk" in types:
                kind = "tabulated n,k"
                for r in rows(next(x for x in data if x["type"] == "tabulated nk")["data"]):
                    lam.append(r[0]); n.append(r[1]); k.append(r[2])
            elif "tabulated n" in types:
                kind = "tabulated n" + (",k" if "tabulated k" in types else "")
                rn = rows(next(x for x in data if x["type"] == "tabulated n")["data"])
                kk = rows(next(x for x in data if x["type"] == "tabulated k")["data"]) if "tabulated k" in types else None
                kx = [r[0] for r in kk] if kk else None; ky = [r[1] for r in kk] if kk else None
                for r in rn:
                    lam.append(r[0]); n.append(r[1]); k.append(interp(kx, ky, r[0]) if kk else None)
            else:
                f = next((x for x in data if x["type"] in ("formula 1", "formula 2")), None)
                if f is None: skipped.append(dict(id=pid, why="unsupported data type: " + ", ".join(types))); continue
                kind = "dispersion formula " + f["type"][-1] + " (fit to measurements)"
                a, b = [float(v) for v in f["wavelength_range"].split()]
                c = [float(v) for v in f["coefficients"].split()]
                kk = rows(next(x for x in data if x["type"] == "tabulated k")["data"]) if "tabulated k" in types else None
                a, b = max(a, LO_UM), min(b, HI_UM)
                if a >= b: skipped.append(dict(id=pid, why="formula range outside 2.5-200 um")); continue
                m = 250; step = (1 / a - 1 / b) / m
                for i in range(m + 1):
                    w = 1 / (1 / b + i * step); v = sellmeier(int(f["type"][-1]), c, w)
                    if v is None: continue
                    lam.append(w); n.append(v)
                    k.append(interp([r[0] for r in kk], [r[1] for r in kk], w) if kk else None)
        except Exception as e:
            skipped.append(dict(id=pid, why="parse error: %s" % e)); continue
        sel = [i for i, w in enumerate(lam) if LO_UM <= w <= HI_UM]
        if len(sel) < 3: skipped.append(dict(id=pid, why="fewer than 3 points between 2.5 and 200 um")); continue
        if len(sel) > MAXPTS: sel = [sel[round(i * (len(sel) - 1) / (MAXPTS - 1))] for i in range(MAXPTS)]
        sel = sorted(sel, key=lambda i: -lam[i])           # ascending wavenumber
        keep, last = [], None                              # drop repeated wavenumbers (some source tables repeat a point)
        for i in sel:
            wn = round(1e4 / lam[i], 2)
            if wn != last: keep.append(i); last = wn
        sel = keep
        doi = re.search(r"https?://doi\.org/([^\"'\s<]+)", y.get("REFERENCES", ""))
        materials.append(dict(
            id=pid, material=mat, page=fn[:-4], kind=kind,
            ref=clean(y.get("REFERENCES")), doi=doi.group(1) if doi else None, comments=clean(y.get("COMMENTS")),
            range_um=[round(min(lam[i] for i in sel), 4), round(max(lam[i] for i in sel), 4)],
            range_cm1=[round(1e4 / max(lam[i] for i in sel), 1), round(1e4 / min(lam[i] for i in sel), 1)],
            has_k=any(k[i] is not None for i in sel),
            wavenumber=[round(1e4 / lam[i], 2) for i in sel],
            n=[round(n[i], 5) for i in sel],
            k=[None if k[i] is None else float("%.5g" % k[i]) for i in sel],
            source=dict(key="rii", path=f"database/data/{rel}/nk/{fn}")))
json.dump(dict(version=2, generated_by="tools/convert_rii.py",
    source=dict(key="rii", name="refractiveindex.info database (M. N. Polyanskiy)", url="https://github.com/polyanskiy/refractiveindex.info-database",
                doi="10.1038/s41597-023-02898-2", license="CC0 1.0 (public domain dedication)", commit=commit, window_um=[LO_UM, HI_UM]),
    materials=materials, skipped=skipped), open(out_path, "w"), separators=(",", ":"), ensure_ascii=False)
print(len(materials), "pages converted,", len(skipped), "skipped;", os.path.getsize(out_path) // 1024, "kB")
