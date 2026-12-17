# Changelog

## v1 (2026-12-17)
### Added
- Page: periodic-table picker, species list with amounts, spectrum plot (absorbance or % transmittance,
  Gaussian / Lorentzian / pseudo-Voigt, reversed x axis, far-IR range, peak labels, per-component on/off),
  "at the cursor" readout with overlaps, peak table, peak finder, database browser, sources table,
  CSV and PNG export. "Your data" is a placeholder for v3.
- Data: 60 entries, 20 cited sources (see db/sources.json).
  - Water gas and liquid: UCI handout, Chaplin/LSBU, Univ. Sydney handout (secondary sources; confidence medium or low).
  - Nitrate (free ion): arXiv:1609.00473 values, with IR-activity statements from Goebbert et al. (nu1 inactive).
  - Ammonium: SSHADE record citing NIST WebBook (nu3, nu4); nu1 and nu2 listed as IR-inactive; nu4 range in ice.
  - Acac: Cr(III)/Mn(III) (18O study), Cu(II), lanthanides (Kerim 1977). No In(acac)3 value found yet.
  - 2-Methoxyethanol: jet-cooled gas phase (Zhou 2023). No liquid-phase value found yet.
  - Silica Si-O-Si: ranges from NBS 1958, Nanoscale Res. Lett. 2014 and two arXiv papers; assignment of the 800 band differs by source.
  - In2O3: 16 TO phonons (J. Appl. Phys. 129, 2021).
  - SnO2: Eu(TO), A2u(TO) from a Raman-based paper (low confidence); Raman-only modes listed as inactive.
### Not done / known gaps
- Sn-O and In-O in organometallic, hydroxide or film form; In-acac; 2-methoxyethanol in liquid; widths and measured strengths.
- Compared against NIST WebBook measured spectra for water, 2-methoxyethanol and acetylacetone: see docs/V1_TEST_REPORT.md (7 matches within 10 cm-1; liquid-water stretch, a combination band and missing C-O bands are the mismatches).
