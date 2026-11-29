# MOSAIC · Matta group website

Live at **https://mattaresearch.com**. Built with Jekyll (no custom plugins) and published by Netlify:
every change merged into `main` goes live a minute or two later. You can edit any file straight on
GitHub (pencil icon, then "Commit changes"); nothing needs touching in Netlify.

## What to edit

| To change | Edit |
| --- | --- |
| People | one file per person in `_people/` |
| News | one file per item in `_news/` (the News page shows the 5 newest, the home page 3) |
| Blog | one file per post in `_posts/`, named `YYYY-MM-DD-short-title.md` |
| Open positions | one file per position in `_positions/` (hidden after its deadline) |
| Publications | nothing: updated from ORCID every Monday |
| Join, Contact, Resources, Teaching, Group manual, Code of conduct | `join.md`, `contact.md`, `resources.md`, `teaching.md`, `group-manual.md`, `COC.md` |
| Menu | `_data/nav.yml` |
| Funder logos | `_data/funders.yml` (images in `assets/img/`) |
| Title, summary, names in bold in publications | `_config.yml` |

Images go in `assets/img/`. Portraits look best at about 900 × 1100 px (portrait).

### People (`_people/firstname-lastname.md`)

```markdown
---
name: Kate Ellis
role: PhD student
status: current        # current or former
order: 7               # position on the page
photo: kate.jpg        # leave out to show initials
start: 2025            # PhD students: shows "Year 1", "Year 2"... rolling over each 1 October
lead: Surman Lab       # optional: first supervisor's group, if not ours
lead_url: https://www.surmanlab.com
---
The bio, shown when visitors hover over (or tap) the photo.
```

When someone leaves, change `status` to `former` and add `year: 2025` (the year they left or finished).
They move to the Former members list, grouped by year. Optionally add `now: Company or University`; leave it out if you don't know.
Former members without a `year` are listed under "Earlier".

### News (`_news/2026-08-26-short-title.md`)

```markdown
---
date: 2026-08-26
title: RSMF grant for MDAnalysis
tag: Grant
link: https://www.mdanalysis.org/2026/08/26/RSMF-grant/   # optional
---
One or two sentences, text only.
```

### Blog post (`_posts/2026-08-10-glass-transition.md`)

```markdown
---
title: Finding the glass transition automatically
doi: 10.26434/chemrxiv.10001947/v3   # optional: adds the citation from the publications list
image: turney2026.jpg                # optional: picture from assets/img/
---
Write the post here. The first paragraph is the teaser on the home and blog pages.
```

### Open position (`_positions/2026-02-postdoc-ai.md`)

```markdown
---
title: Research Associate in generative AI for catalysis
type: Postdoc
deadline: 2026-02-22
link: https://tinyurl.com/PDRAcatalystAI
---
Short description.
```

With no open position, the Join page says "No open positions right now".

## Publications

`.github/workflows/publications.yml` runs `scripts/update_publications.py` every Monday. It reads the ORCID
record (0000-0002-9852-3154), looks each DOI up on Crossref and rewrites `_data/publications.json`. A preprint
whose paper has come out is folded into the paper as a "preprint" link. To run it now: GitHub, **Actions**,
"Update publications from ORCID", **Run workflow**. Entries added to the JSON by hand are kept.

## Running it locally (optional)

```sh
bundle install
bundle exec jekyll serve      # then open http://localhost:4000
```
