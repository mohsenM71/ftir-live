# How data updates work (v5)

Rule: nothing reaches `main` (and so the live site) without the owner's approval.

1. All update work happens on the `data-updates` branch. `main` is never pushed to by an update run.
2. An update run does these steps:
   - `python3 tools/check_updates.py` (is refractiveindex.info newer than `db/optical.json`?).
   - If yes, rebuild with `tools/convert_rii.py`, then run `python3 tools/validate.py` and `python3 tests/test_convert_jarvis.py`.
   - Optional literature additions: new peak entries go into `tools/make_core.py` with a source, a measured/calculated/estimated label and a location in the source. Never an invented peak, strength or citation. Licences are checked first; if copying is not allowed, only a link goes in `db/links.json`.
   - Commit to `data-updates` with a summary of what changed (counts added, changed, removed).
3. The run opens or updates one pull request from `data-updates` to `main`, using the template in `.github/pull_request_template.md`. It does not merge it.
4. The owner reviews the diff and merges, or closes it.
5. JARVIS: `tools/convert_jarvis.py` needs figshare and runs on the owner's machine. The result can be committed to `data-updates` as well.

A scheduled task runs the check monthly and does steps 1 to 3 only when something is new.
