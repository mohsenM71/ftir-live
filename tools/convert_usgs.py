#!/usr/bin/env python3
"""Builds db/usgs_ir.json from the USGS Spectral Library Version 7 (CC0 1.0), mid-IR part only.

Get the data (not reachable from the build sandbox): https://doi.org/10.5066/F7RR1WDJ
Download ASCIIdata_splib07a.zip (or unzip it) and run:
    python3 tools/convert_usgs.py path/to/ASCIIdata_splib07a.zip
    python3 tools/convert_usgs.py path/to/ASCIIdata_splib07a/        (an unzipped folder works too)

Assumptions (check them on your copy; the script stops with a message if they fail):
  - one text file per spectrum: a header line, then one value per line, same channel order as the wavelength file
  - a wavelength file (in micrometres) whose name contains "Nicolet" (the FTIR interferometer channels)
  - deleted channels are very large negative numbers (about -1.23e34)
  - spectra are in folders named ChapterM_Minerals, ChapterO_OrganicCompounds, ...
Only spectra with exactly the Nicolet channel count are kept. Values are reflectance as measured, not absorbance.
Keeps 2.5-25 micrometres (4000-400 cm-1), at most MAXPTS points per spectrum.
"""
import json, os, re, sys, zipfile, io
MAXPTS = 350
LO_UM, HI_UM = 2.5, 25.0
src = sys.argv[1] if len(sys.argv) > 1 else sys.exit(__doc__)
out_path = os.path.join(os.path.dirname(__file__), "..", "db", "usgs_ir.json")

def members():
    if os.path.isdir(src):
        for r, _, fs in os.walk(src):
            for f in fs:
                p = os.path.join(r, f); yield os.path.relpath(p, src).replace(os.sep, "/"), (lambda p=p: open(p, "rb").read())
    else:
        z = zipfile.ZipFile(src)
        for n in z.namelist():
            if not n.endswith("/"): yield n, (lambda n=n: z.read(n))
def values(raw):
    lines = raw.decode("latin-1").splitlines()[1:]
    out = []
    for ln in lines:
        ln = ln.strip()
        if ln: out.append(float(ln.split()[0]))
    return out

ms = list(members())
wl_files = [(n, g) for n, g in ms if re.search(r"wavelength", n, re.I) and re.search(r"nicolet", n, re.I) and n.endswith(".txt")]
if not wl_files: sys.exit("No Nicolet wavelength file found (name containing 'Wavelengths' and 'Nicolet'). Check the download.")
wl_name, g = sorted(wl_files)[0]; wl = values(g())
nch = len(wl)
if not (0.5 < wl[0] < 10 and wl[-1] > 10): sys.exit("Wavelength file does not look like micrometres: %s .. %s" % (wl[0], wl[-1]))
idx = [i for i, w in enumerate(wl) if LO_UM <= w <= HI_UM]
step = max(1, -(-len(idx) // MAXPTS)); idx = idx[::step]
wn = [round(1e4 / wl[i], 2) for i in idx]
print("wavelength file:", wl_name, nch, "channels;", len(idx), "kept")
order = sorted(range(len(idx)), key=lambda k: wn[k]); wn = [wn[k] for k in order]; idx = [idx[k] for k in order]
spectra = []
for n, g in ms:
    if not n.endswith(".txt") or re.search(r"wavelength|bandpass", n, re.I): continue
    ch = re.search(r"Chapter([A-Z])_([A-Za-z]+)", n)
    if not ch: continue
    try: v = values(g())
    except ValueError: continue
    if len(v) != nch: continue
    ys = [v[i] for i in idx]
    if sum(1 for y in ys if y < -1e30) > 0.2 * len(ys): continue
    ys = [None if y < -1e30 else round(y, 4) for y in ys]
    base = os.path.basename(n)[:-4]
    spectra.append(dict(id=base, name=re.sub(r"^splib07[ab]_", "", base).replace("_", " "), chapter=ch.group(2), y=ys))
if not spectra: sys.exit("No spectra matched the Nicolet channel count (%d). The file layout may differ from the assumptions." % nch)
json.dump(dict(version=1, generated_by="tools/convert_usgs.py",
  source=dict(key="usgs-splib7", name="USGS Spectral Library Version 7 (Kokaly et al. 2017)", url="https://doi.org/10.5066/F7RR1WDJ", doi="10.5066/F7RR1WDJ", license="CC0 1.0 (marked on the USGS data release page)", paper="Kokaly et al., USGS Data Series 1035, doi:10.3133/ds1035", quantity="reflectance as measured (FTIR, Nicolet channels)"),
  wavenumber=wn, spectra=spectra), open(out_path, "w"), separators=(",", ":"))
print(len(spectra), "spectra written to", out_path, "(%.1f MB)" % (os.path.getsize(out_path) / 1e6))
