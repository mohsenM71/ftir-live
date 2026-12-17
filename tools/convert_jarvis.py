#!/usr/bin/env python3
"""Builds db/jarvis_index.json from the JARVIS-DFT 3D dataset (dft_3d).

WHAT THIS IS AND IS NOT
The bulk dft_3d table has, per material, only the highest and lowest infrared-active mode frequency
(max_ir_mode, min_ir_mode, in cm-1), not the full list of modes with intensities. Those need the raw
DFPT output (vasprun.xml) from the JARVIS figshare "raw_files" set. So this file is an INDEX: it tells the
page which compounds have calculated IR data and where the IR window of each one lies. It does not draw peaks.

Usage (needs internet access to figshare):
    pip install jarvis-tools
    python3 tools/convert_jarvis.py                      # downloads dft_3d through jarvis-tools
    python3 tools/convert_jarvis.py path/to/dft_3d.json  # or use a file you already have
Licence: check the figshare record of the dataset you download (a JARVIS-DFT figshare record carries CC BY 4.0);
the script copies that statement into the output and the page shows it.
Paper: K. Choudhary et al., npj Comput. Mater. 6, 64 (2020), doi:10.1038/s41524-020-0337-2.
"""
import json, os, re, sys
OUT = os.path.join(os.path.dirname(__file__), "..", "db", "jarvis_index.json")

def num(v):
    try:
        x = float(v)
        return x if x == x and x > 0 else None
    except (TypeError, ValueError):
        return None          # "na", "", None

def elements(formula):
    return sorted(set(re.findall(r"[A-Z][a-z]?", formula or "")))

def convert(records):
    seen, out = set(), []
    for r in records:
        hi, lo = num(r.get("max_ir_mode")), num(r.get("min_ir_mode"))
        if hi is None and lo is None:
            continue
        jid = r.get("jid")
        if not jid or jid in seen:
            continue
        seen.add(jid)
        f = r.get("formula") or ""
        out.append(dict(jid=jid, formula=f, elements=elements(f), spacegroup=r.get("spg_symbol"),
                        max_ir_mode=hi, min_ir_mode=lo, label="calculated", confidence="medium",
                        method="DFPT, OptB88vdW, Gamma point"))
    return sorted(out, key=lambda x: x["jid"])

def main():
    if len(sys.argv) > 1:
        recs = json.load(open(sys.argv[1]))
    else:
        from jarvis.db.figshare import data
        recs = data("dft_3d")
    out = convert(recs)
    json.dump(dict(version=2, generated_by="tools/convert_jarvis.py",
        source=dict(key="jarvis", name="JARVIS-DFT dft_3d (NIST)", url="https://jarvis.nist.gov/jarvisdft",
                    doi="10.1038/s41524-020-0337-2", license="check the dataset's figshare record (CC BY 4.0 seen on a JARVIS-DFT figshare record)",
                    note="Index only: highest and lowest IR-active mode per material; no per-mode spectra."),
        materials=out), open(OUT, "w"), separators=(",", ":"))
    print(len(out), "materials with IR mode limits ->", os.path.abspath(OUT))

if __name__ == "__main__":
    main()
