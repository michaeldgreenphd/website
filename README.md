# michaeldgreen.phd

Personal website of Michael D. Green, PhD — a flat single page, hosted on
GitHub Pages at [www.michaeldgreen.phd](https://www.michaeldgreen.phd/)
(the custom domain is set in `CNAME`). Edit `index.html`, push to `main`,
and the live site updates within a couple of minutes.

## How to edit the page

The homepage is `index.html`; each section is marked with a comment banner.
The contact **email address** is the one thing that is not there — it lives
only in the closing "Getting in touch" block at the end of `faq.html`.

| Section (anchor)      | What to change there                                       |
|-----------------------|------------------------------------------------------------|
| `#about`              | the two bio paragraphs                                      |
| `#research`           | research areas, their blurbs, and the two projects with their figures |
| `#publications`       | the co-author line and intro sentence — the numbers, vine and list are generated |
| `#fun`                | photos, playlist, podcasts                                   |
| `#cv`                 | the three training stops, expertise, select service and awards |
| `#media`              | photos, six highlights, and the full list of appearances     |
| `#blog`               | logo and blurb — the post count, fern and recent posts are generated |
| `#contact`            | Signal, social links, collaboration interests (email: see `faq.html`) |
| masthead              | name, role line, intro sentence, header link row            |

**Do not hand-edit the blocks between `<!-- data:… -->` and `<!-- /data:… -->`
markers** (citation metrics and their sparkline, the citations table,
the publication vine, the small leaves under each research area, the
publication list, the ORCID "updated" date, recent posts, the fern, the
media, blog and CV tallies).
`scripts/render_snapshot.py` regenerates them from the JSON data files and
would overwrite any manual change. To change how they look, edit that script.

**The publication vine.** Each leaf is one paper. ORCID supplies the
published ones by itself. `papers.json` holds what ORCID can't know, and you
edit it by hand when your CV changes:

- `under_review`: a bud each. Add `"preprint"` with its DOI if there is one,
  and leave the journal out.
- `accepted`: a half-filled leaf marked "Accepted". When a paper is accepted,
  move its entry here from `under_review` and give it a `"year"`.
- `published_areas`: which research areas a published paper belongs to, by
  DOI. An empty list means none.
- `published_not_on_orcid`: published papers ORCID doesn't list yet.
- `published_preprints`: preprints whose paper is out, so each paper shows
  once.

When ORCID lists a paper that is still in `under_review` or `accepted` under
the same title, the leaf takes over and the workflow run prints a reminder to
delete the entry. If the title changed on the way, delete it yourself, or the
paper shows twice. The areas are `ai`, `discrimination`, `trials` and
`social`. A typo in the file leaves the old vine in place and adds a warning
to the run.

**The two project figures.** The Patient Words sentence and the Civic Sample
chart are typed into `index.html` by hand, drawing and numbers alike, and do
not update by themselves. The chart prints the date of its data. Their
numbers are in the script at the end of the file (`WORDS` and `REPORTING`).

**Adding a media appearance.** Copy an existing entry in the full list
(`ul#media-appearances`), keep the list newest first, and set its `data-kind` to
`podcast`, `news`, `blog` (a guest post on someone else's blog) or `talk`.
Your own Not Being Green posts are not listed there: their count, the fern
and the recent posts in the blog section update by themselves. The six
highlights above the list (`ul.picks`) are picked by hand. The counts under the "Media & Writing"
heading come from those tags: they update at the next twice-daily data
refresh, or straight away if you run `python scripts/render_snapshot.py`.
On the page each count also opens the full list at that kind.

**Updating the CV counts.** The numbers under the "Curriculum Vitae" heading
come from `cv_counts.json`. When you upload a new CV, edit the counts (and,
if a count changes between one and several, its label) in that file. They
show on the site after the next data refresh, or straight away if you run
the renderer. A typo in the file leaves the old numbers in place and adds a
warning to the workflow run. The same file's `career_stages` label the rows
of the citations table ("PhD year 1" … "postdoc year 1"); a stage with no
`to` year keeps counting on its own, so edit it only when your role changes.

**Printing.** Printing the homepage, or saving it as a PDF from the print
dialog, gives a plain paper layout: light colours, no sticky bar or embeds,
and the folded lists open, with each publication's DOI printed after its
title. On an
iPhone use Share → Print (Share → PDF skips the print layout).

When your role changes, update the masthead role line **and** the
`jobTitle`/`affiliation` values in the JSON-LD block in `<head>`.

On laptop screens each section is laid out as two columns: the section
heading sits in a left rail and stays in view while you scroll that
section; everything else sits in the `<div class="section-body">` that
follows the heading. When you add to a section, put the new paragraph,
list or figure **inside that `section-body` div**, or it lands in the wrong
column on wide screens. Phones and tablets show one column regardless.

## Automatic data

Three scripts run twice a day via GitHub Actions
(`.github/workflows/update-scholar.yml`) and write `scholar_stats.json`,
`citations_over_time.png`, `citations_over_time_dark.png`,
`substack_posts.json`, and `orcid_works.json`; a separate step checks those
files (`scripts/stage_data.py`) and `scripts/render_snapshot.py` renders them
into `index.html`. The bot then commits whatever changed, so pull before
editing a local clone (editing in the GitHub web editor is unaffected).

A red run means a script crashed and should be looked at; a Google Scholar
block only produces a warning and the previous numbers stay in place.
Details, including the optional ScraperAPI key, are in
`docs/SCHOLAR_PIPELINE.md`. To change the ORCID iD or the Substack feed,
edit the constants at the top of `scripts/fetch_orcid.py` and
`scripts/fetch_substack.py`.

## Adding files

See `docs/UPLOADING_FILES_GUIDE.md`. In short: manuscripts go in
`manuscripts/`, CVs in `cv/`, photos in `images/`, and the CV is linked from
two places in `index.html` (the header link row and the top of the CV
section) that both need updating when a new dated CV is uploaded.

## Repository layout

```
website/
├── index.html                  # The site (single page)
├── 404.html                    # Not-found page; forwards old root-level PDF links
├── published-manuscripts.html  # Manuscript PDFs, by year
├── faq.html                    # Contact FAQ
├── theme.css                   # Tokens and font faces for the two secondary pages above
├── _config.yml                 # Keeps the Markdown notes and scripts/ off the published site
├── fonts/                      # Self-hosted Fraunces, DM Sans, IBM Plex Mono
├── images/, cv/, manuscripts/  # Assets (see docs/UPLOADING_FILES_GUIDE.md)
├── scripts/                    # Data pipeline (fetch_*.py, stage_data.py, render_snapshot.py, plants.py)
├── cv_counts.json, papers.json # Edited by hand from the CV
├── .github/workflows/          # Twice-daily data refresh
├── .github/dependabot.yml      # Weekly PR to update the pinned workflow actions
├── scholar_stats.json, substack_posts.json, orcid_works.json,
│   citations_over_time*.png    # Generated — do not edit by hand
└── docs/                       # Pipeline and upload guides, plus BACKLOG.md (parked work)
```

The previous tabbed version of the site is preserved in git history at
commit `60bd128` — view it at
<https://github.com/michaeldgreenphd/website/blob/60bd128/tabbed-site.html>
or restore it with `git show 60bd128:tabbed-site.html > tabbed-site.html`.
