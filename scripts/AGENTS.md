# scripts/ — the data pipeline

Read together with the root `AGENTS.md`. These scripts are run by
`.github/workflows/update-scholar.yml`; its schedule, pins and commit step
are described in `.github/workflows/AGENTS.md`.

- `fetch_scholar.py`: four attempts of 90 seconds each (direct, then
  free-proxy rotation), each in a subprocess that is killed on timeout. A
  Google block ends in a `::warning::` and keeps the cached numbers —
  routine, not a failure. scholarly's `MaxTriesExceededException` and
  `DOSException`, timeouts, and any other error raised on a Google block
  page (consent, "unusual traffic", captcha) or a page that is not
  Scholar's (a free proxy's junk) count as blocks; the page is the last one
  scholarly received, kept by a hook on its `Navigator._get_soup`. An error
  on a page Scholar served (recognised by its site-wide `gs_`/`gsc_` markup
  or "Google Scholar" title, so a profile redesign still counts) or before
  any page arrived exits 1 as a real bug. A successful fetch warns if the
  page check stops recognising Scholar's page; then update
  `BLOCK_PAGE_MARKERS` / `SCHOLAR_MARKUP_RE`. Refusing an empty or zero payload is the only sanity
  guard; do not add a never-lower or percentage rule (settled
  decision, root `AGENTS.md`). Bump `CHART_STYLE_VERSION` whenever the
  chart's palette or styling changes (the PNGs are no longer shown on the
  page, see `docs/BACKLOG.md`); otherwise the PNGs are re-rendered
  only when the data changes.
- `fetch_substack.py`: keeps the cached posts on a transient failure but
  fails loudly when the cache is older than `MAX_CACHE_AGE_DAYS` (30). It
  also writes `post_count`, the number of posts Not Being Green has
  published, counted from the blog's `sitemap.xml` (distinct `/p/` addresses
  on its own host): the feed carries only the newest 20, and Substack's
  archive API is undocumented and has changed. A failed count keeps the
  cached one with a `::warning::`. A
  successful fetch refreshes the cache's `updated` date weekly
  (`REFRESH_AFTER_DAYS`) even when the posts are unchanged, so that age
  counts from the last good fetch; expect one small data commit a week.
- `fetch_orcid.py`: keeps its cache on any failure. Publication links are
  built only as `https://doi.org/<DOI>`; a work without a well-formed DOI
  is listed without a link. Each work keeps its ORCID `source` (not
  rendered), and works added to or removed from the record are printed as
  `::notice::` lines in the run summary.
- `render_snapshot.py` splices generated HTML between the
  `<!-- data:NAME -->` markers in `index.html`. It is deterministic — no
  timestamps, no run-dependent ordering — and a second run on unchanged
  data prints "index.html data blocks unchanged." It omits works typed
  `conference-abstract` and `conference-poster` on purpose. Three tallies
  are built by the shared `render_tally()` so they look alike. `media-tally` counts the
  `data-kind` of each entry in the hand-curated `ul#media-appearances` in
  `index.html` itself; an entry without a known kind prints a
  `::warning::` and is left out of the count. `blog-tally` shows
  `post_count` from `substack_posts.json` as "personal blog posts on Not
  Being Green" (linked), and `fern` draws one leaflet per post; a missing
  count prints a `::warning::` and leaves both out. `cv-tally` reads the
  owner's hand-edited `cv_counts.json`; if that file is malformed the run
  prints a `::warning::` and leaves the block as it was. Neither fails the
  data refresh.
- The publication vine (`vine`, and `area-KEY` for the leaves under each
  research area) joins `orcid_works.json` with the owner's hand-edited
  `papers.json`. Every paper appears once: `vine_papers()` leaves preprints
  off, because their paper is already a bud or a leaf. Nothing in either
  file can stop the refresh: an unusable `papers.json` warns and leaves the
  vine as it was; a new ORCID paper without an area, a preprint
  `papers.json` doesn't know, or an entry ORCID has caught up with each
  print a `::warning::` that says what to edit. `plants.py` only draws; it
  is given strings that are already escaped.
- The citations draw from `scholar_stats.json` twice: `render_metrics()`
  sets a word-sized SVG sparkline inside the metrics line, and
  `render_chart()` writes a table of years with inline bars on one
  zero-based scale. The last year counts as partial (open end dot, dashed
  unfilled bar) when it is the year of the file's own `updated` date, never
  the clock, so the output stays deterministic. The stage column comes from
  `career_stages` in `cv_counts.json`; a malformed entry warns and leaves
  the column blank.
- `stage_data.py` runs only in the workflow's `publish` job, standard
  library only: `import DIR` copies the fetched data files in after
  checking each one, and `check` refuses the commit if anything but the
  data files and the `<!-- data: -->` blocks of `index.html` changed.
- Keep both escaping layers: the fetch scripts' `clean_text()` (tags
  stripped, entities decoded, before writing JSON) and the renderer's
  `clean()` / `safe_url()` (escaped on output; links only for http(s)
  URLs). The root reviewer checklist explains why.
- A new script must be added to `on.push.paths` in the workflow or it
  never gets a test run.
- After any change: `python -m py_compile scripts/*.py`, then run the
  renderer twice.
