# Build scripts for industry, business type, customers and revenue

These scripts add `industries`, `types`, `sells`, `about` and `revenue` to `data/directory.json`, and ten columns to three CSV files. They don't touch the data that was there before.

The scripts that first collected the companies, funds and websites are not here. Their output is an input to this build (see `crawl/` below).

## Set up

Python 3.12 with `numpy`, `scikit-learn` and `fastembed`. Run everything from this folder. Downloads and generated files stay here too, and git ignores them.

## Tags

| Step | Command | What it does |
|---|---|---|
| 1 | `python text.py` | One text record per company, from `crawl/` |
| 2 | `python emb.py` | Turns each text into a vector (slow) |
| 3 | `python clf.py` | Keyword scores, using the patterns in `rules.py` |
| 4 | `python multi.py 1`, then `2`, `3`, `4` | A model for each business type and customer tag |
| 5 | `python stack.py` | The industry model |
| 6 | `python final.py` | Tags for companies described in English |
| 7 | `python emb_ml.py`, then `python ml.py` | Tags for companies described in other languages |

`lab1.txt` and `lab3.txt` are hand labels used for tuning. `lab2.txt` is the test set, so don't tune on it. The first column is a position in `samples.json`. `hand.txt` holds the tags of the largest companies, set by hand.

## Revenue

| Step | Command | What it does |
|---|---|---|
| 1 | `python entrackr.py`, then `python ent_titles.py` | Figures from Entrackr headlines |
| 2 | `python wd.py` | Figures from Wikidata |
| 3 | `python rev.py` | Merges every source and keeps the latest dated figure |
| 4 | `python formd.py`, then `python fdfinal.py` | Ranges declared on SEC Form D (needs the tags) |
| 5 | `python merge.py` | The final revenue record |

## Publish and test

1. `python assemble.py` puts the tags together.
2. `python publish.py` is a dry run. `python publish.py write` changes the files in `data/`.
3. `python test_final.py` scores the tags on the test set.
4. `node test_site.mjs` checks the filters in Chrome. It needs the site running at http://localhost:4173.

## Inputs to download

| Put it in | From |
|---|---|
| `crawl/` | Output of the first collection: `meta/`, `yc/` and `in/` |
| `sec/<tag>-<year>.json` | `https://data.sec.gov/api/xbrl/frames/us-gaap/<tag>/USD/CY<year>.json`, for the tags listed in `rev.py` and 2023 to 2026 |
| `fd/offerings.csv.gz` | https://huggingface.co/datasets/weio-ops/sec-form-d (CC BY 4.0) |
| `rev/items.tsv` | Wikidata query: `SELECT ?c ?site WHERE { ?c wdt:P2139 ?v ; wdt:P856 ?site }` |
| `rev/cik.tsv` | Wikidata query: `SELECT ?c ?site ?cik WHERE { ?c wdt:P5531 ?cik ; wdt:P856 ?site }` |
| `rev/cur.tsv` | Wikidata query: `SELECT ?u ?iso WHERE { ?u wdt:P498 ?iso }` |
| `ent/urls.txt` | Article addresses from the Entrackr sitemaps, one per line. Also make an empty `ent/titles/` folder |
| `arr/aft.html` | https://aifundingtracker.com/ai-arr-leaderboard/ |
| `arr/vavc.html`, `arr/wars.html` | https://valueaddvc.com/rankings/highest-revenue-private-companies-2026 and https://valueaddvc.com/ai-revenue-wars |
| `arr/inc25.html`, `arr/inc26.html` | Inc42's FY25 and FY26 financial trackers (links in `inc.py`) |
| `lean/lean.csv` | The table on https://leanaileaderboard.com, as CSV |

`rates.json` holds the exchange rates of 24 December 2026, from frankfurter.dev.

## Before you rebuild

Some files point to companies by their position in `directory.json`: `samples.json`, `revown.py`, `revhand.py`, `entrackr.py` and `rev.py`. If the company list is ever rebuilt in a different order, update those positions first.
