#!/usr/bin/env python3
"""Builds db/core.json and db/sources.json (the v1 hand-checked dataset).
Every number here was read from the cited source. Nothing is estimated by us.
Run:  python3 tools/make_core.py && python3 tools/validate.py
"""
import json, os, re
OUT = os.path.join(os.path.dirname(__file__), "..", "db")

SOURCES = {
 "uci-water": dict(ref="Absorption spectra of gaseous, liquid and solid water (course handout, tables of water band positions)", url="https://chem.uci.edu/~unicorn/249/Handouts/waterbands.pdf", doi=None, license="not stated; values only, no spectra copied", kind="secondary compilation"),
 "lsbu-water": dict(ref="M. Chaplin, Water Structure and Science: Water vibrational spectrum", url="https://water.lsbu.ac.uk/water/water_vibrational_spectrum.html", doi=None, license="not stated; values only", kind="secondary compilation"),
 "sydney-water": dict(ref="Univ. Sydney CHEM2401 problem sheet q17 (2010): liquid water mode and libration frequencies; the page cites no original source", url="https://scilearn.sydney.edu.au/fychemistry/chem2401/q17_2010.pdf", doi=None, license="not stated; values only", kind="teaching handout"),
 "bergonzi-water": dict(ref="I. Bergonzi, L. Mercury, Gibbs free energy of liquid water derived from infrared measurements, Phys. Chem. Chem. Phys. (2014), DOI from the RSC author-version URL C4CP03466J", url="https://doi.org/10.1039/C4CP03466J", doi="10.1039/C4CP03466J", license="journal article; value only", kind="primary"),
 "nist-ir-readings": dict(ref="NIST Chemistry WebBook, IR spectra (SRD 69): positions read by us from the JCAMP-DX files with an automatic peak picker on 2026-12-17; see docs/V1_TEST_REPORT.md. The spectra themselves are NOT stored here.", url="https://webbook.nist.gov/chemistry/", doi=None, license="NIST data compilation is copyrighted; only a few band positions are quoted, spectra are link-only", kind="primary (our readings of a measured spectrum)"),
 "no3-arxiv": dict(ref="Ab-initio study of structural, vibrational and optical properties of solid oxidizers (free NO3- internal vibrations quoted in Sec. 3.2.1)", url="https://arxiv.org/pdf/1609.00473", doi=None, license="arXiv preprint; values only", kind="secondary (quoted free-ion values)"),
 "no3-fhi": dict(ref="Goebbert, Garand, Wende, Bergmann, Meijer, Asmis, Neumark, Infrared spectroscopy of the microhydrated nitrate ions NO3-(H2O)1-6, J. Phys. Chem. A (2009)", url="https://www.fhi.mpg.de/649492/280.pdf", doi=None, license="journal article; statements only", kind="primary"),
 "no3-jcp2010": dict(ref="Paper on nitrate anion IR/Raman splitting in dilute solution and calculations (J. Chem. Phys. 2010; title and authors not captured, check URL)", url="https://perso.ensta-paris.fr/~boisson/papiers/jcpA_2010.pdf", doi=None, license="journal article; statements only", kind="primary (to be re-checked)"),
 "nh4-sshade": dict(ref="SSHADE molecule record MOLION NH4+ (vibration table; the record says the values are from the NIST WebBook)", url="https://sshade.eu/data/specie/MOLION_NH4_+", doi=None, license="check SSHADE terms before copying more than values", kind="secondary (database record)"),
 "nh4-crofton": dict(ref="M. W. Crofton, T. Oka, Infrared studies of molecular ions. I. The nu3 band of NH4+, J. Chem. Phys. 79, 3157 (1983)", url="https://doi.org/10.1063/1.446147", doi="10.1063/1.446147", license="journal article; value only", kind="primary"),
 "nh4-ice": dict(ref="Origin of the 6.85 micron band near young stellar objects: the ammonium ion (NH4+) revisited (laboratory ices, NH4+ nu4 band)", url="https://arxiv.org/pdf/astro-ph/0212230", doi=None, license="arXiv preprint; values only", kind="primary"),
 "acac-crmn": dict(ref="Infrared Absorption Spectra of the 18O-Labeled Acetylacetonates of Cr(III) and Mn(III)", url="https://scilit.net/publications/ee32c94e403ed6e327c6614900c543f3", doi=None, license="journal article; values only", kind="primary"),
 "acac-cu": dict(ref="Article on metal-oxygen and carbonyl frequencies of chelates (Cu acetylacetonate: nu(C=O) 1577, nu(M-O) 451 cm-1); title not captured", url="https://journals.indianapolis.iu.edu/index.php/ias/article/download/6758/6968/13082", doi=None, license="journal article; values only", kind="primary (to be re-checked)"),
 "acac-ln": dict(ref="F. M. A. Kerim, H. F. Aly, A. El-Agramy, Infrared absorption spectra of some lanthanide acetylacetonate complexes, Proc. Indian Acad. Sci. 85, 559 (1977)", url="https://doi.org/10.1007/BF03051404", doi="10.1007/BF03051404", license="journal article; values only", kind="primary"),
 "sio2-jres": dict(ref="Infrared spectra of SiO2 and GeO2 polymorphs (quartz, vitreous silica, etc.), J. Res. Natl. Bur. Stand. 61 (1958)", url="https://nvlpubs.nist.gov/nistpubs/jres/61/jresv61n1p61_a1b.pdf", doi=None, license="US government work; public domain", kind="primary"),
 "sio2-pmc": dict(ref="Silica band assignments, Table 1, Nanoscale Res. Lett. 9, 234 (2014)", url="https://pmc.ncbi.nlm.nih.gov/articles/PMC4049393/table/T1", doi="10.1186/1556-276X-9-234", license="open access; values only", kind="primary"),
 "sio2-arx1702": dict(ref="Pore ordering in mesoporous matrices induced by different directing agents (silica bands 1050, 800, 450 cm-1)", url="https://arxiv.org/pdf/1702.00366", doi=None, license="arXiv preprint; values only", kind="primary"),
 "sio2-arx1412": dict(ref="Resistance switching devices based on amorphous insulator-metal thin films (Table 6.1, SiO2:Pt film)", url="https://arxiv.org/pdf/1412.2083", doi=None, license="arXiv thesis; values only", kind="primary"),
 "in2o3-feneberg": dict(ref="Optical phonon modes, static and high frequency dielectric constants, and effective electron mass parameter in cubic In2O3, J. Appl. Phys. 129 (2021), Table II ('This work' FPSQ fits)", url="https://arxiv.org/abs/2104.14611", doi="10.1063/5.0052848", license="arXiv preprint; values only", kind="primary"),
 "sno2-ters": dict(ref="Invoking forbidden modes in SnO2 nanoparticles using tip enhanced Raman spectroscopy (assigns Eu(TO) 248, A2u(TO) 502, A2u(LO) 694 cm-1)", url="https://arxiv.org/pdf/1508.07797", doi=None, license="arXiv preprint; values only", kind="primary (indirect: Raman experiment)"),
 "sno2-sers": dict(ref="Surface-enhanced Raman scattering of SnO2 bulk material and colloidal solutions (mode counts, Raman modes 478, 633, 776 cm-1)", url="https://arxiv.org/pdf/1112.1813", doi=None, license="arXiv preprint; values only", kind="primary"),
 "me2-zhou": dict(ref="X. Zhou et al., Vibrational spectroscopy of neutral and cationic 2-Methoxyethanol, J. Mol. Struct. 1294, 136389 (2023), Fig. 3", url="https://doi.org/10.1016/j.molstruc.2023.136389", doi="10.1016/j.molstruc.2023.136389", license="journal article; values only", kind="primary"),
 "valdez-inno3": dict(ref="M. Valdez, C. R. Allen, M. A. Patel, J. Roy, K. Tan, R. Addou, H. E. Katz, J. W. P. Hsu, Evolution of Acetylacetone from Solution to Film in Indium Nitrate Combustion Sol-Gel, Inorg. Chem. 65(23), 12863-12874 (2026); positions as printed in Secs. 3.2-3.4 (ATR and transmission FTIR; In(NO3)3, AcAcH, NH4OH in 2-methoxyethanol)", url="https://pmc.ncbi.nlm.nih.gov/articles/PMC13273810/", doi="10.1021/acs.inorgchem.6c00711", license="CC-BY-NC-ND 4.0; only band positions and the authors' assignments are quoted, with citation; no text or figures copied", kind="primary"),
 "wiki-ir-corr": dict(ref="Wikipedia, Infrared spectroscopy correlation table (retrieved 2026-12-18). Methyl rows read directly from the page text; the other ranges are as summarised from the page by the fetch tool, so they are rough. The page itself cites G. Socrates, Infrared and Raman Characteristic Group Frequencies (2004), P. Larkin (2011) and K. Nakamoto (2009). Check any value you rely on against the page or those books", url="https://en.wikipedia.org/wiki/Infrared_spectroscopy_correlation_table", doi="", license="Wikipedia text is generally CC BY-SA 4.0; the fetch did not show a licence line, so confirm before redistributing. Only numeric ranges are used, with citation", kind="secondary"),
 "wiki-mh": dict(ref="Wikipedia, Transition metal hydride, Spectroscopy section: terminal metal hydrides show nu(M-H) in the range 2200 to 1500 cm-1, intensity variable (retrieved 2026-12-18)", url="https://en.wikipedia.org/wiki/Transition_metal_hydride", doi="", license="Wikipedia text is generally CC BY-SA 4.0; confirm before redistributing. Only a numeric range is used, with citation", kind="secondary"),
 "tkachenko-2022": dict(ref="Y. Tkachenko, P. Niedzielski, FTIR as a Method for Qualitative Assessment of Solid Samples in Geochemical Research: A Review, Molecules 27(24), 8846 (2022), Table 2 (wavenumbers compiled from many studies of soils, ores and minerals; the fetch tool summarised the table, so check a value against the paper before relying on it)", url="https://pmc.ncbi.nlm.nih.gov/articles/PMC9780788", doi="10.3390/molecules27248846", license="CC BY 4.0; only numbers and assignments quoted, with citation", kind="secondary (review table)"),
 "elgayyar-2025": dict(ref="T. Elgayyar, F. Azzolina-Jury, F. Thibault-Starzyk, Infrared spectroscopy at the surface of carbonates, Phys. Chem. Chem. Phys. (2025), Table 1: approximate IR frequency ranges of the four carbonate-ion modes (technique not stated on the page)", url="https://pubs.rsc.org/en/content/articlehtml/2025/cp/d5cp02197a", doi="10.1039/D5CP02197A", license="CC BY 3.0; only numbers quoted, with citation", kind="secondary (review table)"),
 "lane-2007": dict(ref="M. D. Lane, Mid-infrared emission spectroscopy of sulfate and sulfate-bearing minerals, Am. Mineral. 92, 1-18 (2007). EMISSION spectra of mineral powders: band positions can differ a little from absorption spectra. Aqueous-ion values are the paper's quotation of Nakamoto (1986)", url="https://doi.org/10.2138/am.2007.2170", doi="10.2138/am.2007.2170", license="journal article (licence not seen); band positions only, with citation", kind="primary (emission) / secondary (aqueous ion)"),
 "riaz-2025": dict(ref="A. A. Riaz, C. Kalha, M. Basso, M. Furedi, A. Regoutz, The influence of stabiliser concentration on the formation of In2O3 thin films, J. Mater. Chem. C 13, 177-184 (2025); ATR-FTIR of 0.1 M In(NO3)3 in 2-methoxyethanol with MEA stabiliser; assignments in ESI Table S1", url="https://doi.org/10.1039/d4tc03116d", doi="10.1039/d4tc03116d", license="CC BY 3.0; only numbers and assignments quoted, with citation", kind="primary"),
 "sharma-sno2": dict(ref="K. K. Sharma, Rohit, S. Machinao, R. Karuppannan, (111) Facet-engineered SnO2 as Electron Transport Layer for Efficient and Stable Triple-Cation Perovskite Solar Cells, arXiv:2502.15327 (preprint; year and licence not shown on the page). Fig. 1c: FTIR of the powder from a SnCl4.5H2O precursor; assignments as stated by the authors", url="https://arxiv.org/abs/2502.15327", doi="10.48550/arXiv.2502.15327", license="arXiv preprint; band positions only, with citation", kind="primary (preprint)"),
 "bousquet-in2o3": dict(ref="Bousquet et al., Computational study of indium oxide photoelectrodes, arXiv:2503.07795 (preprint; year not shown on the page). Sec. 3.1.1: measured O-H stretch bands of (001) In2O3 nanocubes quoted in the text (spectrum itself is in the SI); the authors call agreement with their calculation only qualitative", url="https://arxiv.org/abs/2503.07795", doi="", license="arXiv preprint; licence line not seen; band positions only, with citation", kind="primary (preprint)"),
}


E = []   # entries
def add(species, name, formula, elements, bond, vib, mode, ph, src, loc, label, conf, *,
        c=None, lo=None, hi=None, fwhm=None, wcls=None, wnote="", cls="unknown", active="yes", plot=None,
        coord=None, cond="", notes=""):
    pos = {k: v for k, v in dict(center=c, min=lo, max=hi).items() if v is not None}
    assert pos or active == "no", mode
    if plot is None: plot = (active == "yes")
    E.append(dict(
        id=species + "-" + re.sub(r"[^a-z0-9]+", "-", mode.replace("ν", "nu").replace("δ", "d").replace("'", "p").lower()).strip("-"),
        species=species, name=name, formula=formula, elements=elements, bond=bond,
        vibration=vib, mode=mode, pos=pos, width=dict(fwhm=fwhm, cls=wcls, note=wnote),
        strength=dict(rel=None, cls=cls, quantitative=False),
        ir_active=active, plot=plot, phase=ph, coordination=coord, conditions=cond,
        source=dict(key=src, location=loc), label=label, confidence=conf, notes=notes))

# ---------------- water, gas ----------------
name, f, el = "Water (gas)", "H2O", ["H", "O"]
for mode, vib, c in [("ν1", "sym_stretch", 3657.05), ("ν2", "bend", 1594.75), ("ν3", "asym_stretch", 3755.93)]:
    add("h2o-gas", name, f, el, "O-H" if vib != "bend" else "H-O-H", vib, mode, "gas", "uci-water", "Table: main vibrations of water isotopologues, H2 16O", "measured", "medium", c=c,
        notes="Band origin of a rotation-vibration band; the real gas spectrum is many narrow lines, not one peak. Width here is only the display width.")
# ---------------- water, liquid ----------------
name = "Water (liquid)"
add("h2o-liquid", name, f, el, "O-H", "stretch", "ν1 + ν3 envelope", "liquid", "bergonzi-water", "abstract: stretching band centred at 3400", "measured", "medium", c=3400, lo=3277, hi=3490, wcls="broad", wnote="one broad H-bonded envelope; width not quantified",
    notes="ν1 and ν3 overlap into one band. Range edges are the separate values quoted by the Univ. Sydney handout and Chaplin/LSBU (3277 or 3280 for ν1, 3490 for ν3). NIST neat-liquid spectrum (Coblentz, 4 cm-1) is saturated from about 3296 to 3459, see docs/V1_TEST_REPORT.md.")
add("h2o-liquid", name, f, el, "H-O-H", "bend", "ν2", "liquid", "lsbu-water", "table: liquid H2O (25 C), ν2 1643.5", "measured", "medium", c=1643.5, cond="25 C", notes="Sydney handout gives 1645; Chaplin/LSBU gives 1643.5. NIST neat liquid: maximum at 1637.7 (our reading).")
add("h2o-liquid", name, f, el, "O-H", "other", "ν2+libration", "liquid", "lsbu-water", "table: liquid H2O (25 C), combination ν2 + libration 2127.5", "measured", "medium", c=2127.5, cond="25 C", notes="Combination band, much weaker than the bend (the table gives molar absorption 3.50 vs 21.8 M-1 cm-1 for ν2).", cls="weak")
add("h2o-liquid", name, f, el, "O...O (H-bond network)", "lattice", "libration L1", "liquid", "sydney-water", "assignment table, L1 395.5", "measured", "low", c=395.5, notes="Hindered rotations (librations) of the H-bond network. Other sources describe a broad libration band in the 500-700 region; assignment names differ.")
add("h2o-liquid", name, f, el, "O...O (H-bond network)", "lattice", "libration L2", "liquid", "sydney-water", "assignment table, L2 686.3", "measured", "low", c=686.3)

# ---------------- nitrate ----------------
name, f, el = "Nitrate ion (free ion, D3h)", "NO3-", ["N", "O"]
common = dict(coord="planar D3h anion, no counter-ion, no solvent",
              cond="idealised free-ion frequencies; real salts and solutions shift them")
add("no3-free", name, f, el, "N-O", "asym_stretch", "ν3 (e')", "free_ion", "no3-arxiv", "Sec. 3.2.1: 1385 (E)", "measured", "medium", c=1385, cls="strong", **common,
    notes="Doubly degenerate. FHI/Asmis: IR-active. JCP 2010 paper: most intense IR band of the ion; in dilute solution it splits by 35-60 cm-1 because the ion loses D3h symmetry.")
add("no3-free", name, f, el, "N-O", "bend", "ν2 (a2'')", "free_ion", "no3-arxiv", "Sec. 3.2.1: 820 (A2)", "measured", "medium", c=820, cls="weak", **common,
    notes="Out-of-plane bend. IR-active. Goebbert et al. say the two bends are IR-active but low in intensity.")
add("no3-free", name, f, el, "N-O", "bend", "ν4 (e')", "free_ion", "no3-arxiv", "Sec. 3.2.1: 725 (E)", "measured", "medium", c=725, cls="weak", **common,
    notes="In-plane bend. IR-active, low intensity (Goebbert et al.).")
add("no3-free", name, f, el, "N-O", "sym_stretch", "ν1 (a1')", "free_ion", "no3-arxiv", "Sec. 3.2.1: 1050 (A1), Raman active only", "measured", "medium", c=1050, active="no", plot=False, **common,
    notes="Not IR-active for the planar D3h ion (also stated by Goebbert et al.). Raman only. Not drawn.")

# ---------------- ammonium ----------------
name, f, el = "Ammonium ion (gas-phase ion)", "NH4+", ["N", "H"]
cm = dict(coord="Td, isolated ion", cond="gas-phase ion; value from record that cites NIST WebBook")
add("nh4-gas", name, f, el, "N-H", "asym_stretch", "ν3 (f2)", "gas", "nh4-sshade", "vibration table V3: 3335.8 (Ne matrix 3357.5)", "measured", "medium", c=3335.8, **cm,
    notes="Crofton & Oka (1983) give a ν3 band origin of 3343.130 cm-1 from gas-phase rotation-vibration spectra; the two values differ by about 7 cm-1 and we have not resolved why.")
add("nh4-gas", name, f, el, "N-H", "bend", "ν4 (f2)", "gas", "nh4-sshade", "vibration table V4: 1447.2 (Ne matrix 1442.5)", "measured", "medium", c=1447.2, **cm)
add("nh4-gas", name, f, el, "N-H", "sym_stretch", "ν1 (a1)", "gas", "nh4-sshade", "vibration table V1", "measured", "medium", active="no", plot=False, **cm, notes="IR inactive (Td), Raman active. Position not taken from this record.")
add("nh4-gas", name, f, el, "N-H", "bend", "ν2 (e)", "gas", "nh4-sshade", "vibration table V2", "measured", "medium", active="no", plot=False, **cm, notes="IR inactive (Td), Raman active. Position not taken from this record.")
add("nh4-ice", "Ammonium ion in H2O-dominated ice", f, el, "N-H", "bend", "ν4 in ice", "solid", "nh4-ice", "summary item 1: ν4 shifts from about 1480 to 1420 on warming 12 to 280 K", "measured", "medium", lo=1420, hi=1480, coord="NH4+ in H2O/CO2/NH3/O2 photolysis ice", cond="12-280 K laboratory ice", notes="Position depends on temperature and on the counter-ion; shown as a range.")

# ---------------- acac ----------------
for sp, metal, label in [("acac-cr", "Cr", "Cr(III)"), ("acac-mn", "Mn", "Mn(III)")]:
    nm, fm, el = "Acetylacetonate in %s(acac)3" % metal, "%s(C5H7O2)3" % metal, ["C", "H", "O", metal]
    kw = dict(coord="%s tris(acac), chelated through two O" % label, cond="phase not stated in the abstract")
    add(sp, nm, fm, el, "C=O", "stretch", "ν(C=O) coupled", "unknown", "acac-crmn", "abstract: about 1570", "measured", "medium", c=1570, **kw, notes="Source says the band at about 1570 has C=O stretching character (18O shifts); about 1520 is C=C. Quoted for Cr(III) and Mn(III) together.")
    add(sp, nm, fm, el, "C=C", "stretch", "ν(C=C) coupled", "unknown", "acac-crmn", "abstract: about 1520", "measured", "medium", c=1520, **kw)
    add(sp, nm, fm, el, "C-H (CH3)", "bend", "δas(CH3)", "unknown", "acac-crmn", "abstract: about 1425", "measured", "medium", c=1425, **kw, notes="Source says the band 'must be' the asymmetric CH3 bend.")
    add(sp, nm, fm, el, "M-O", "stretch", "ν(M-O)", "unknown", "acac-crmn", "abstract: 590", "measured", "low", c=590, **kw, notes="Source says 'to an M-O stretching' for 590; low confidence because the original uses 'probably'.")
nm, fm, el = "Acetylacetonate in Cu(acac)2", "Cu(C5H7O2)2", ["C", "H", "O", "Cu"]
kw = dict(coord="Cu(II) bis(acac) chelate", cond="phase not captured from the page; re-check source")
add("acac-cu", nm, fm, el, "C=O", "stretch", "ν(C=O)", "unknown", "acac-cu", "text: 1577", "measured", "low", c=1577, **kw)
add("acac-cu", nm, fm, el, "M-O", "stretch", "ν(M-O)", "unknown", "acac-cu", "text: 451", "measured", "low", c=451, **kw)
nm, fm, el = "Acetylacetonate in lanthanide tris(acac)", "Ln(C5H7O2)3", ["C", "H", "O", "Ln"]
add("acac-ln", nm, fm, el, "M-O", "stretch", "ν(Ln-O)", "solid", "acac-ln", "abstract: 530 +/- 5", "measured", "medium", c=530, lo=525, hi=535, coord="Ln(III) acac, 12 lanthanides", cond="KBr pellet and CHCl3 solution (both used in the study; which spectrum gave 530 not captured)", notes="Phase 'solid' assumes the KBr pellet; the study also used CHCl3 solution. Lanthanides are not selectable yet; the element list only has C, H, O.")

# ---------------- 2-methoxyethanol ----------------
name, f, el = "2-Methoxyethanol (gas, jet-cooled)", "CH3OCH2CH2OH", ["C", "H", "O"]
kw = dict(coord="isolated molecule; intramolecular O-H...O hydrogen bond", cond="supersonic jet in He; conformer-selected, so bands are sharper and shifted vs liquid")
add("me2-gas", name, f, el, "O-H", "stretch", "ν1 (OH)", "gas", "me2-zhou", "Fig. 3: 3635 (sharp, intense)", "measured", "medium", c=3635, cls="strong", **kw, notes="Intramolecular H-bonded OH. In the neat liquid this band is expected far lower and broader because of intermolecular H-bonding; no liquid value has been found yet.")
for c_, vib, m_, note in [(2840, "sym_stretch", "νs(CH2) shoulder", "Sum of CH2 symmetric stretches ν6, ν8"), (2898, "asym_stretch", "νas(CH2) + combinations", "Tentative; combinations and overtones"), (2933, "stretch", "ν3 + overtones", "Strong; mixed assignment"), (2959, "other", "2δ(CH3) overtone", "Shoulder; overtone of CH3 bend"), (2974, "asym_stretch", "νas(CH3)", "Shoulder")]:
    add("me2-gas", name, f, el, "C-H", vib, m_, "gas", "me2-zhou", "Fig. 3, 2700-3100 region (assignments tentative per the paper)", "measured", "low", c=c_, cls="unknown", **kw, notes=note)

kg = dict(coord="room-temperature gas", cond="NIST MSDC gas-phase IR spectrum, low resolution; positions are our readings of the file")
add("me2-gasrt", "2-Methoxyethanol (gas, room temperature)", f, el, "O-H", "stretch", "ν(OH)", "gas", "nist-ir-readings", "C3H8O2, CAS 109-86-4, gas, MSDC-IR", "measured", "medium", c=3638, cls="unknown", **kg, notes="Agrees with the jet-cooled value 3635 (Zhou 2023) within 3 cm-1.")
add("me2-gasrt", "2-Methoxyethanol (gas, room temperature)", f, el, "C-H", "stretch", "ν(CH) 2894", "gas", "nist-ir-readings", "same file", "measured", "medium", c=2894, **kg)
add("me2-gasrt", "2-Methoxyethanol (gas, room temperature)", f, el, "C-H", "stretch", "ν(CH) 2934", "gas", "nist-ir-readings", "same file", "measured", "medium", c=2934, **kg)
add("me2-gasrt", "2-Methoxyethanol (gas, room temperature)", f, el, "C-O", "stretch", "ν(C-O) 1138", "gas", "nist-ir-readings", "same file", "measured", "medium", c=1138, **kg, notes="Strongest band in the 900-1250 region of the file; assignment to C-O stretching is the usual group-frequency one for ethers and alcohols, not taken from the source file.", cls="unknown")
add("me2-gasrt", "2-Methoxyethanol (gas, room temperature)", f, el, "C-O", "stretch", "ν(C-O) 1062", "gas", "nist-ir-readings", "same file", "measured", "medium", c=1062, **kg, notes="As above.")
add("me2-gasrt", "2-Methoxyethanol (gas, room temperature)", f, el, "C-O", "stretch", "ν(C-O) 1186", "gas", "nist-ir-readings", "same file", "measured", "low", c=1186, **kg, notes="Weaker band; as above.")
ks = dict(coord="10 % in CCl4 (3800-1300 cm-1), 10 % in CS2 (1300-670), versus solvent", cond="Coblentz spectrum, 4 cm-1, CsBr cell; bands overlap solvent windows")
add("me2-ccl4", "2-Methoxyethanol (10 % in CCl4)", f, el, "O-H", "stretch", "ν(OH) H-bonded", "solution", "nist-ir-readings", "C3H8O2, Coblentz, solution", "measured", "medium", c=3456, wcls="broad", **ks, notes="Strong, saturated in the file; the maximum is only approximate.")
add("me2-ccl4", "2-Methoxyethanol (10 % in CCl4)", f, el, "O-H", "stretch", "ν(OH) less bonded", "solution", "nist-ir-readings", "same file", "measured", "medium", c=3602, **ks, notes="Weaker feature on the high side of the broad band.")
for c_ in (2926, 2887, 2830, 2989):
    add("me2-ccl4", "2-Methoxyethanol (10 % in CCl4)", f, el, "C-H", "stretch", "ν(CH) %d" % c_, "solution", "nist-ir-readings", "same file", "measured", "medium", c=c_, **ks)
add("me2-ccl4", "2-Methoxyethanol (10 % in CCl4)", f, el, "C-O", "stretch", "ν(C-O) 1058", "solution", "nist-ir-readings", "same file", "measured", "medium", c=1058, **ks, notes="Saturated in the file; assignment to C-O stretching is the usual group-frequency one, not taken from the source.")

# ---------------- silica ----------------
name, f, el = "Silica network (amorphous SiO2 / silica gel)", "SiO2", ["Si", "O"]
kw = dict(coord="corner-sharing SiO4, Q4", cond="room temperature; KBr, film or ATR depending on source")
add("sio2-glass", name, f, el, "Si-O-Si", "asym_stretch", "νas(Si-O-Si)", "solid", "sio2-pmc", "Table 1: 1000-1300 (maximum about 1083)", "measured", "high", lo=1050, hi=1100, c=1083, cls="strong", **kw,
    notes="Range 1050-1100 is where the band maximum is reported across sources (arXiv:1702.00366 gives 1050, NBS 1958 gives about 1100, a SiO2 film gives 1057). The full band spans about 1000-1300 and shifts with density and cations. Strength: arXiv:1412.2083 calls 1057 the strongest characteristic peak of its SiO2 film.")
add("sio2-glass", name, f, el, "Si-O-Si", "sym_stretch", "νs(Si-O-Si) / bend", "solid", "sio2-jres", "abstract: group frequencies near 1100, 800, 480", "measured", "medium", c=800, lo=790, hi=810, **kw,
    notes="Assignment disagrees between sources: symmetric stretch (arXiv:1702.00366) or Si-O-Si bend (about 809, Table 1 of Nanoscale Res. Lett. 9, 234). Its size is used as a crystallinity indicator.")
add("sio2-glass", name, f, el, "Si-O-Si", "rock", "rocking(Si-O-Si)", "solid", "sio2-arx1702", "text: 1050, 800 and 450", "measured", "medium", lo=450, hi=480, c=460, **kw,
    notes="450 (arXiv:1702.00366), about 463 (arXiv:1412.2083, film), near 480 (NBS 1958).")

# ---------------- In2O3 ----------------
name, f, el = "Indium oxide (bixbyite In2O3)", "In2O3", ["In", "O"]
TO = [594.9, 561.0, 534.0, 470.0, 408.2, 384.7, 362.2, 327.3, 309.7, 260.2, 216.3, 172, 154.2, 150.5, 126.4, 99.0]
for i, w in enumerate(TO, 1):
    add("in2o3", name, f, el, "In-O", "lattice", "Tu-%d TO" % i, "solid", "in2o3-feneberg", "Table II, Tu-%d" % i, "measured", "high", c=w,
        coord="bixbyite, InO6; Tu mode, transverse optical", cond="single-crystal bulk, room temperature, spectroscopic ellipsometry (50-3000 cm-1)",
        notes="Mode positions are TO frequencies from ellipsometry (dielectric function). Powder or thin-film absorption bands lie between TO and LO and can differ. Strength not given in the source.")

# ---------------- SnO2 ----------------
name, f, el = "Tin dioxide (rutile SnO2)", "SnO2", ["Sn", "O"]
kw = dict(coord="rutile, SnO6", cond="25 nm nanoparticles, tip-enhanced Raman experiment; TO assignments are indirect")
add("sno2", name, f, el, "Sn-O", "lattice", "Eu(TO)", "solid", "sno2-ters", "text: new peaks at 248, 502, 694 assigned to Eu(TO), A2u(TO), A2u(LO)", "measured", "low", c=248, **kw, notes="IR-active (Eu is triply degenerate). Position comes from a Raman-based study, not an IR spectrum. Check against an IR or ellipsometry source before relying on it.")
add("sno2", name, f, el, "Sn-O", "lattice", "A2u(TO)", "solid", "sno2-ters", "same passage: 502", "measured", "low", c=502, **kw, notes="IR-active (A2u, non-degenerate). Same caveat as Eu(TO).")
add("sno2", name, f, el, "Sn-O", "lattice", "A2u(LO)", "solid", "sno2-ters", "same passage: 694", "measured", "low", c=694, plot=False, **kw, notes="Longitudinal mode: seen in reflectance or nanoparticle spectra, not drawn as an absorption peak.")
for c_, m_ in [(478, "Eg"), (633, "A1g"), (776, "B2g")]:
    add("sno2", name, f, el, "Sn-O", "lattice", m_ + " (Raman)", "solid", "sno2-sers", "results: 478, 633, 776 (Eg, A1g, B2g)", "measured", "high", c=c_, active="no", plot=False, coord="rutile, SnO6", cond="Raman spectrum of bulk SnO2", notes="Raman-active only. Source: two IR-active modes (A2u and Eu); Eg, A1g, B2g are Raman-only. Not drawn.")


# ---------------- In(NO3)3 / In(acac)3 / AcAcH / NH4+ (Valdez et al. 2026) ----------------
V = "valdez-inno3"
def vadd(sp, nm, f_, el_, bond, vib, mode, ph, loc, c, coord, cond, notes=""):
    add(sp, nm, f_, el_, bond, vib, mode, ph, V, loc, "measured", "medium", c=c, coord=coord, cond=cond, notes=notes)
n_, f_, e_ = "Indium nitrate (as-received powder)", "In(NO3)3", ["In", "N", "O"]
vadd("inno3-solid", n_, f_, e_, "N-O", "stretch", "ν(NO) bidentate", "solid", "Sec. 3.2, Fig. 2a: 1507", 1507, "bidentate nitrate on In", "FTIR of the as-received powder (hydrated; a 1633 water bend is also reported and not entered here)")
vadd("inno3-solid", n_, f_, e_, "N-O2", "asym_stretch", "νas(NO2) bidentate", "solid", "Sec. 3.2, Fig. 2a: 1282", 1282, "bidentate nitrate on In", "FTIR of the as-received powder")
n_ = "Indium nitrate in 2-methoxyethanol (solution)"
vadd("inno3-2moe", n_, f_, e_, "N-O", "stretch", "ν(NO)", "solution", "Sec. 3.2/3.3.1, Fig. 2a and 3a: 1515", 1515, "nitrate coordinated to In (authors' reading)", "solution in 2-MOE, ATR; spectra referenced to 2-MOE")
vadd("inno3-2moe", n_, f_, e_, "N-O2", "asym_stretch", "νas(NO2)", "solution", "Sec. 3.2/3.3.1, Fig. 2a and 3a: 1293", 1293, "nitrate coordinated to In (authors' reading)", "solution in 2-MOE, ATR; spectra referenced to 2-MOE")
n_ = "Indium nitrate spin-coated film (dried)"
vadd("inno3-film", n_, f_, e_, "N-O", "stretch", "ν(NO)", "film", "Sec. 3.2, Fig. 2a: 1488", 1488, "coordinated nitrate", "film from In(NO3)3 in 2-MOE, broadened and shifted from the solution values (authors)")
vadd("inno3-film", n_, f_, e_, "N-O2", "asym_stretch", "νas(NO2)", "film", "Sec. 3.2, Fig. 2a: 1308", 1308, "coordinated nitrate", "film from In(NO3)3 in 2-MOE, broadened and shifted from the solution values (authors)")
n_ = "Ammonium in an In(NO3)3 film"
vadd("nh4-film", n_, "NH4+", ["N", "H"], "N-H", "bend", "umbrella bend", "film", "Sec. 3.4.1, Fig. 5a: 1425", 1425, "NH4+ in the film", "transmission FTIR of a film made with NH4OH present", "Authors assign 1425 to the NH4+ umbrella bending.")
n_, f_, e_ = "Indium acetylacetonate In(acac)3 (powder)", "In(C5H7O2)3", ["In", "C", "H", "O"]
vadd("inacac-solid", n_, f_, e_, "C=O / C=C", "stretch", "ν(CO/CC) keto-enol 1569", "solid", "Sec. 3.2, Fig. 2b: 1569", 1569, "chelated acac on In", "powder")
vadd("inacac-solid", n_, f_, e_, "C=O / C=C", "stretch", "ν(CO/CC) keto-enol 1525", "solid", "Sec. 3.2, Fig. 2b: 1525", 1525, "chelated acac on In", "powder")
n_ = "Indium acetylacetonate In(acac)3 in 2-methoxyethanol (solution)"
vadd("inacac-2moe", n_, f_, e_, "C=O / C=C", "stretch", "ν(CO/CC) keto-enol 1577", "solution", "Sec. 3.2, Fig. 2b: 1577", 1577, "chelated acac on In", "solution in 2-MOE")
vadd("inacac-2moe", n_, f_, e_, "C=O / C=C", "stretch", "ν(CO/CC) keto-enol 1526", "solution", "Sec. 3.2, Fig. 2b: 1526", 1526, "chelated acac on In", "solution in 2-MOE")
n_ = "Indium acetylacetonate In(acac)3 film (no nitrate)"
for c_, m_, v_ in [(1587, "ν(CO/CC) 1587", "stretch"), (1524, "ν(CO/CC) 1524", "stretch"), (1387, "δ(CH3)", "bend")]:
    vadd("inacac-film", n_, f_, e_, "C=O / C=C" if v_ == "stretch" else "C-H (CH3)", v_, m_, "film", "Sec. 3.4.1, Fig. 5a: %s" % c_, c_, "chelated acac on In", "film")
n_ = "Acac coordinated to In, in In(NO3)3 + AcAcH solution"
vadd("inacac-mix", n_, "acac-", ["In", "C", "H", "O"], "C=O / C=C", "stretch", "ν(CO/CC) keto-enol 1583", "solution", "Sec. 3.3.1: 1583", 1583, "In-coordinated acac- in presence of nitrate", "ATR, In(NO3)3 + AcAcH in 2-MOE, difference spectrum")
vadd("inacac-mix", n_, "acac-", ["In", "C", "H", "O"], "C=O / C=C", "stretch", "ν(CO/CC) keto-enol 1526", "solution", "Sec. 3.3.1: 1526", 1526, "In-coordinated acac- in presence of nitrate", "ATR, In(NO3)3 + AcAcH in 2-MOE, difference spectrum")
vadd("inacac-mix", n_, "acac-", ["In", "C", "H", "O"], "C-H (CH3)", "bend", "δ(CH3) and/or free NO3-", "solution", "Sec. 3.3.1/3.3.2: 1378", 1378, "In-coordinated acac- in presence of nitrate", "ATR difference spectrum", "The authors say δ(CH3) of acac- and free nitrate (1380) overlap and cannot be separated.")
n_, f_, e_ = "Free acetylacetone (AcAcH) in 2-methoxyethanol", "C5H8O2", ["C", "H", "O"]
vadd("acach-2moe", n_, f_, e_, "C=O", "stretch", "ν(CO) keto 1726", "solution", "Sec. 3.2, Fig. 2b: 1726", 1726, "free, not bound to In", "solution in 2-MOE")
vadd("acach-2moe", n_, f_, e_, "C=O", "stretch", "ν(CO) keto 1704", "solution", "Sec. 3.2, Fig. 2b: 1704", 1704, "free, not bound to In", "solution in 2-MOE")
vadd("acach-2moe", n_, f_, e_, "C=O / C=C", "stretch", "ν(CO/CC) enol 1617", "solution", "Sec. 3.2, Fig. 2b: 1617", 1617, "free, not bound to In", "solution in 2-MOE")


# ---------------- general functional-group ranges (not species: used only for identifying peaks) ----------------
G = "wiki-ir-corr"
def g(sid, name, el, bond, vib, mode, loc, *, c=None, lo=None, hi=None, broad=False, notes="", src=G):
    add("grp-" + sid, "General range: " + name, "", el, bond, vib, mode, "unknown", src, loc, "estimated", "low", c=c, lo=lo, hi=hi,
        wcls="broad" if broad else None, plot=False,
        notes=("Empirical correlation range for the group in many compounds, not a measurement of one substance. " + notes).strip())
g("ch-alkyl", "C-H alkyl", ["C", "H"], "C-H", "stretch", "ν(C-H) alkyl", "alkyl stretches near 2850-2960 (as summarised)", lo=2850, hi=2960)
g("ch-methyl", "C-H methyl", ["C", "H"], "C-H", "stretch", "ν(C-H) methyl", "table row: methyl 2870, medium to strong", c=2870)
g("ch-methyl", "C-H methyl", ["C", "H"], "C-H", "bend", "δ(C-H) methyl", "table row: methyl 1380, weak", c=1380, notes="Overlaps free nitrate (~1380) and acac CH3 bends.")
g("ch-unsat", "C-H vinyl or aromatic", ["C", "H"], "C-H", "stretch", "ν(C-H) =C-H", "vinyl and aromatic C-H around 3000-3100 (as summarised)", lo=3000, hi=3100)
g("ch-alkynyl", "C-H alkynyl", ["C", "H"], "C-H", "stretch", "ν(≡C-H)", "alkynyl C-H near 3300 (as summarised)", c=3300)
g("ch-aldehyde", "C-H aldehyde", ["C", "H"], "C-H", "stretch", "ν(C-H) aldehyde, 2820", "aldehyde C-H near 2720 and 2820 (as summarised)", c=2820)
g("ch-aldehyde", "C-H aldehyde", ["C", "H"], "C-H", "stretch", "ν(C-H) aldehyde, 2720", "aldehyde C-H near 2720 and 2820 (as summarised)", c=2720)
g("cc-alkene", "C=C alkene", ["C"], "C=C", "stretch", "ν(C=C) alkene", "isolated alkenes around 1640-1680 (as summarised)", lo=1640, hi=1680)
g("cc-arom", "aromatic ring C=C", ["C"], "C=C", "stretch", "ν(C=C) aromatic ring", "aromatic ring bands roughly 1450-1600 (as summarised)", lo=1450, hi=1600)
g("cc-alkyne", "C≡C terminal alkyne", ["C"], "C≡C", "stretch", "ν(C≡C)", "terminal alkynes near 2100-2140 (as summarised)", lo=2100, hi=2140)
g("co-carbonyl", "C=O carbonyl", ["C", "O"], "C=O", "stretch", "ν(C=O) general", "most carbonyls about 1650-1820 (as summarised)", lo=1650, hi=1820)
g("co-ketone", "C=O ketone or aldehyde", ["C", "O"], "C=O", "stretch", "ν(C=O) ketone/aldehyde", "ketones and aldehydes typically near 1685-1775 (as summarised)", lo=1685, hi=1775)
g("co-ester", "C=O ester", ["C", "O"], "C=O", "stretch", "ν(C=O) ester", "esters near 1735 (as summarised)", c=1735)
g("oh-free", "O-H free (alcohol or phenol)", ["O", "H"], "O-H", "stretch", "ν(O-H) free", "free alcohols and phenols near 3610-3670 (as summarised)", lo=3610, hi=3670)
g("oh-hbond", "O-H hydrogen-bonded", ["O", "H"], "O-H", "stretch", "ν(O-H) H-bonded", "hydrogen-bonded alcohols and phenols 3200-3400 (as summarised)", lo=3200, hi=3400, broad=True)
g("oh-acid", "O-H carboxylic acid", ["O", "H"], "O-H", "stretch", "ν(O-H) carboxylic acid", "carboxylic acids broad near 3000 (as summarised)", c=3000, broad=True)
g("nh-amine", "N-H primary amine stretch", ["N", "H"], "N-H", "stretch", "ν(N-H) primary amine", "primary amines two bands 3400-3500 (as summarised)", lo=3400, hi=3500)
g("nh-amine", "N-H primary amine bend", ["N", "H"], "N-H", "bend", "δ(N-H) primary amine", "primary amines 1560-1640 (as summarised)", lo=1560, hi=1640)
g("nh-ammonium", "N-H ammonium", ["N", "H"], "N-H", "stretch", "ν(N-H) ammonium", "ammonium ions broad 2400-3200 (as summarised)", lo=2400, hi=3200, broad=True)
g("co-single", "C-O single bond (alcohols, ethers, esters, acids)", ["C", "O"], "C-O", "stretch", "ν(C-O)", "C-O generally about 1000-1300 (as summarised)", lo=1000, hi=1300)
g("cn-nitrile", "C≡N nitrile", ["C", "N"], "C≡N", "stretch", "ν(C≡N)", "nitriles near 2230-2250 (as summarised)", lo=2230, hi=2250)
g("mh-terminal", "M-H terminal metal hydride", ["H", "M"], "M-H", "stretch", "ν(M-H) terminal", "terminal metal hydrides 2200 to 1500, intensity variable", lo=1500, hi=2200, src="wiki-mh", notes="Position depends on the metal's electronegativity.")


# ---------------- v5.9 literature round: carbonates, sulfates, phosphates, silicates, Fe oxides, In and Sn species ----------------
# Mineral and ion patterns are stored as "grp-" species: used only to NAME uploaded peaks, never drawn,
# because not every band of each mineral was read (e.g. no calcite nu3 value was read), so a drawn spectrum would mislead.
def m(sid, name, el, bond, vib, mode, src, loc, *, c=None, lo=None, hi=None, ph="solid", ia="yes", lab="measured", conf="medium", broad=False, notes=""):
    add("grp-" + sid, name, "", el, bond, vib, mode, ph, src, loc, lab, conf, c=c, lo=lo, hi=hi, wcls="broad" if broad else None,
        plot=False, active=ia, notes=notes)

# carbonate ion, generic ranges (Elgayyar 2025, Table 1)
for md, vb, lo_, hi_, ia_ in [("ν1", "sym_stretch", 1070, 1090, "unknown"), ("ν2", "bend", 850, 880, "yes"), ("ν3", "asym_stretch", 1400, 1500, "yes"), ("ν4", "bend", 700, 750, "yes")]:
    m("carbonate-" + md, "Carbonate ion CO3 2- (generic range)", ["C", "O"], "C-O", vb, md + " carbonate", "elgayyar-2025", "Table 1, carbonate ion modes",
      lo=lo_, hi=hi_, ph="unknown", ia=ia_, lab="estimated", notes="Approximate ranges for carbonate minerals in general. nu1 is IR-weak or inactive in the free ion and only weakly seen in solids." if md == "ν1" else "Approximate range for carbonate minerals in general.")
m("calcite", "Calcite CaCO3 (pattern)", ["Ca", "C", "O"], "C-O", "bend", "ν2 875", "tkachenko-2022", "Table 2, calcite: 875 (CO3 band)", c=875)
m("calcite", "Calcite CaCO3 (pattern)", ["Ca", "C", "O"], "C-O", "bend", "ν4 712", "tkachenko-2022", "Table 2, calcite: 712 (CO3 band)", c=712)
m("dolomite", "Dolomite CaMg(CO3)2 (pattern)", ["Ca", "Mg", "C", "O"], "C-O", "bend", "ν2 880", "tkachenko-2022", "Table 2, dolomite: 880 (CO3 band)", c=880)
m("dolomite", "Dolomite CaMg(CO3)2 (pattern)", ["Ca", "Mg", "C", "O"], "C-O", "bend", "ν4 730", "tkachenko-2022", "Table 2, dolomite: 730 (CO3 band)", c=730)

# sulfate ion in water (Lane 2007 Introduction, quoting Nakamoto 1986). Td ion: only nu3 and nu4 are IR-active.
for md, vb, cc, ia_ in [("ν3", "asym_stretch", 1105, "yes"), ("ν4", "bend", 611, "yes"), ("ν1", "sym_stretch", 983, "no"), ("ν2", "bend", 450, "no")]:
    add("so4-aq", "Sulfate ion in water", "SO4 2-", ["S", "O"], "S-O", vb, md, "solution", "lane-2007", "Introduction: aqueous sulfate ~1105 (ν3), ~983 (ν1), ~611 (ν4), ~450 (ν2); only ν3 and ν4 IR-active", "measured", "medium",
        c=cc, active=ia_, plot=(ia_ == "yes"), coord="free tetrahedral ion in water", cond="value quoted by Lane from Nakamoto (1986), not measured by us", cls="strong" if md == "ν3" else "unknown",
        notes="Td symmetry: nu1 and nu2 are Raman-only. In solids (see the sulfate minerals) the symmetry drops and nu1 appears." if ia_ == "no" else "")
# sulfate minerals (Lane 2007, emission spectra). Shoulders and 'subtle' bands were not entered.
SM = {
 "gypsum": ("Gypsum CaSO4.2H2O (pattern)", ["Ca", "S", "O", "H"], "Fig. 3 / Table 2", [("ν3", 1155), ("ν1", 1010), ("ν4", 676), ("ν4", 604)]),
 "anhydrite": ("Anhydrite CaSO4 (pattern)", ["Ca", "S", "O"], "Fig. 1 section", [("ν3", 1200), ("ν3", 1158), ("ν4", 687), ("ν4", 619), ("ν4", 596)]),
 "barite": ("Barite BaSO4 (pattern)", ["Ba", "S", "O"], "Fig. 1 section", [("ν3", 1220), ("ν3", 1128), ("ν1", 981), ("ν4", 641), ("ν4", 611), ("ν2", 487), ("ν2", 464)]),
 "celestine": ("Celestine SrSO4 (pattern)", ["Sr", "S", "O"], "Fig. 1 section", [("ν3", 1238), ("ν3", 1138), ("ν1", 991), ("ν4", 648), ("ν4", 614), ("ν2", 471)]),
 "alunite": ("Alunite KAl3(SO4)2(OH)6 (pattern)", ["K", "Al", "S", "O", "H"], "Fig. 2 section", [("ν3", 1266), ("ν3", 1115), ("ν1", 1027), ("ν4", 692), ("ν4", 630), ("ν2", 430)]),
 "jarosite": ("Jarosite KFe3(SO4)2(OH)6 (pattern)", ["K", "Fe", "S", "O", "H"], "Fig. 2 section", [("ν3", 1220), ("ν3", 1112), ("ν1", 1006), ("ν4", 635), ("ν2", 445)]),
}
VB = {"ν1": "sym_stretch", "ν2": "bend", "ν3": "asym_stretch", "ν4": "bend"}
for k, (nm_, el_, loc_, bands) in SM.items():
    for md, cc in bands:
        m(k, nm_, el_, "S-O", VB[md], "%s %d" % (md, cc), "lane-2007", "%s: %s at %d (emission spectrum)" % (loc_, md, cc), c=cc,
          notes="From an EMISSION spectrum of a mineral powder (Lane 2007); absorption positions may differ slightly.")

# phosphates, silicates, iron oxides (Tkachenko and Niedzielski 2022, Table 2: values compiled from soils, ores and minerals)
T = "tkachenko-2022"
m("phosphate-nu", "Phosphate P-O (phosphate rocks)", ["P", "O"], "P-O", "asym_stretch", "ν(P-O)", T, "Table 2, phosphate rocks: 1182-1005 (ν P-O)", lo=1005, hi=1182, broad=True)
m("phosphate-b1", "Phosphate O-P-O bend (phosphate rocks)", ["P", "O"], "O-P-O", "bend", "δ(O-P-O) sym", T, "Table 2, phosphate rocks: 634-539 (δ O-P-O)", lo=539, hi=634)
m("phosphate-b2", "Phosphate O-P-O bend (phosphate rocks)", ["P", "O"], "O-P-O", "bend", "δ(O-P-O) asym", T, "Table 2, phosphate rocks: 516-451 (δ O-P-O)", lo=451, hi=516)
m("kaolinite", "Kaolinite or dickite Si-O", ["Al", "Si", "O"], "Si-O", "stretch", "ν(Si-O)", T, "Table 2: kaolinite/dickite 1120-1000 (ν Si-O)", lo=1000, hi=1120, broad=True)
m("chrysotile", "Chrysotile Si-O", ["Mg", "Si", "O"], "Si-O", "stretch", "ν(Si-O)", T, "Table 2: chrysotile 960 (main ν Si-O)", c=960)
m("montmorillonite", "Montmorillonite Si-O", ["Al", "Si", "O"], "Si-O", "stretch", "ν(Si-O)", T, "Table 2: montmorillonite 1030 (ν Si-O)", c=1030)
m("goethite", "Goethite FeOOH", ["Fe", "O", "H"], "O-H", "stretch", "ν(OH) 3416", T, "Table 2, goethite (iron ore): 3416 (ν a-OH)", c=3416, broad=True)
m("goethite", "Goethite FeOOH", ["Fe", "O", "H"], "O-H", "stretch", "ν(OH) 3133", T, "Table 2, goethite (iron ore): 3133 (ν a-OH)", c=3133, broad=True)
m("goethite", "Goethite FeOOH", ["Fe", "O", "H"], "O-H", "bend", "δ(OH) 892", T, "Table 2, goethite (iron ore): 892 (δ b-OH)", c=892)
m("goethite", "Goethite FeOOH", ["Fe", "O", "H"], "O-H", "bend", "δ(OH) 795", T, "Table 2, goethite (iron ore): 795 (δ b-OH)", c=795)
m("hematite", "Hematite Fe2O3", ["Fe", "O"], "Fe-O", "lattice", "ν(Fe-O) 471", T, "Table 2, hematite (iron ore): 471", c=471)
m("hematite", "Hematite Fe2O3", ["Fe", "O"], "Fe-O", "lattice", "ν(Fe-O) 540-545", T, "Table 2, hematite (iron ore): 540 or 545", lo=540, hi=545)

# In(OH)3 forming in an indium nitrate sol (Riaz et al. 2025; ESI Table S1 read from the supplementary PDF text)
RZ = "riaz-2025"
n_, f_, e_ = "In(OH)3 forming in In(NO3)3 / 2-methoxyethanol sol", "In(OH)3", ["In", "O", "H"]
for md, vb, bd, cc, loc_ in [("ν(OH) 3226", "stretch", "O-H", 3226, "ESI Table S1: 3226 O-H (In(OH)3)"), ("δ(OH) 1647", "bend", "O-H", 1647, "ESI Table S1: 1647 O-H (In(OH)3)"), ("ν(In-O) 414", "lattice", "In-O", 414, "ESI Table S1: 414 In-O (In(OH)3/In2O3)")]:
    add("inoh3-sol", n_, f_, e_, bd, vb, md, "solution", RZ, loc_, "measured", "medium", c=cc, coord="In(OH)3 forming by hydrolysis (authors); In-O and In-OH are hard to tell apart", cond="ATR of 0.1 M In(NO3)3.3H2O in 2-MOE, 0 to 24 h, solvent subtracted",
        notes="The same paper's nitrate bands (1516 and 1296 in ESI Table S1) agree with the 1515 and 1293 already entered from Valdez et al.; not duplicated here.")

# SnO2 precursor powder (Sharma et al., arXiv:2502.15327, Fig. 1c)
SN = "sharma-sno2"
n_, f_, e_ = "Tin oxide precursor powder (from SnCl4.5H2O in water)", "SnOx(OH)y", ["Sn", "O", "H"]
for md, vb, bd, cc, loc_ in [("ν(Sn-O) 490", "stretch", "Sn-O", 490, "Fig. 1c: 490 Sn-O stretching"), ("δ(O-Sn-O) 606", "bend", "O-Sn-O", 606, "Fig. 1c: 606 O-Sn-O bending"),
                             ("ν(Sn-O) 924", "stretch", "Sn-O", 924, "Fig. 1c: 924 Sn-O stretching (authors' assignment)"), ("ν(Sn-OH) 1102", "stretch", "Sn-OH", 1102, "Fig. 1c: 1102 Sn-OH stretching (authors' assignment)"),
                             ("δ(H-O-H) 1612", "bend", "H-O-H", 1612, "Fig. 1c: 1612 H-O-H bending"), ("ν(O-H) 3358", "stretch", "O-H", 3358, "Fig. 1c: 3358 O-H stretching (water)")]:
    add("snox-precursor", n_, f_, e_, bd, vb, md, "solid", SN, loc_, "measured", "low", c=cc, coord="hydrous tin(IV) oxide precursor, not crystalline SnO2",
        cond="powder dried from the precursor sol; assignments as stated by the authors, who cite earlier papers", notes="Preprint; 924 and 1102 are less common assignments, so treat them with care. A 2448 band assigned to C-H by the authors was not entered (it is close to CO2 from air).")

# Surface hydroxyls on In2O3 nanocubes (Bousquet et al., arXiv:2503.07795, Sec. 3.1.1, measured values quoted in the text)
BQ = "bousquet-in2o3"
for md, cc, wd in [("ν(OH) 3228", 3228, True), ("ν(OH) 3650", 3650, False), ("ν(OH) 3675", 3675, False)]:
    add("in2o3-surfoh", "Surface hydroxyls on In2O3 (001) nanocubes", "In2O3", ["In", "O", "H"], "O-H", "stretch", md, "solid", BQ, "Sec. 3.1.1 text: 3228 (broad), twin peaks 3650 and 3675", "measured", "low",
        c=cc, coord="hydroxylated In2O3 (001) surface", cond="nanocubes; spectrum in the paper's SI, only the positions quoted in the text are used",
        notes="Preprint. Authors' calculated (SCAN, AIMD) O-H peaks near 3300, 3600 and 3700 are not entered.")

json.dump(dict(version=1, generated_by="tools/make_core.py", peaks=E), open(os.path.join(OUT, "core.json"), "w"), indent=1, ensure_ascii=False)
json.dump(dict(version=1, sources=SOURCES), open(os.path.join(OUT, "sources.json"), "w"), indent=1, ensure_ascii=False)
print(len(E), "peaks,", len(SOURCES), "sources")
