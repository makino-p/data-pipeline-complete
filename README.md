# data-pipeline-complete

> Complete Pipeline — End-to-End Data Product

`ETL` `Web Scraping` `Pandas` `API Integration` `CSV`

---

## Overview

Create a complete end-to-end data product combining all skills.

This is the capstone project: scrape → clean → enrich → analyze → report.

PHASE 1 — EXTRACT:
  * Scrape http://quotes.toscrape.com — all pages, all author bios
  * Fetch https://jsonplaceholder.typicode.com/users (10 users as "team" data)
  * Generate product sales data: 400 rows across 5 product lines

PHASE 2 — TRANSFORM:
  * Clean quotes: normalize text, extract word count, categorize by tag
  * Clean author data: parse birth dates, calculate age, normalize location
  * Clean sales: fix dates/prices, remove dupes, calculate r

## Features

- Scrape http://quotes.toscrape.com — all pages, all author bios
- Fetch https://jsonplaceholder.typicode.com/users (10 users as "team" data)
- Generate product sales data: 400 rows across 5 product lines
- Clean quotes: normalize text, extract word count, categorize by tag
- Clean author data: parse birth dates, calculate age, normalize location
- Clean sales: fix dates/prices, remove dupes, calculate revenue
- Cross-reference: map quote authors to fictional "sales regions" by birth country
- Feature engineering: quote_sentiment_proxy (positive/negative/neutral tag count),
- Author analysis: most prolific, most tagged, geographic distribution
- Sales analysis: revenue by region, product, month; trend detection
- Tag analysis: co-occurrence matrix (which tags appear together)
- Combined insight: do regions with more quotes have higher sales? (fun correlation)
- final_report.xlsx with 7 sheets: Executive Summary, Authors, Quotes,
- quotes_clean.csv, authors_clean.csv, sales_clean.csv
- insights.json (key metrics as machine-readable output)
- Orchestrate all phases with timing and progress logs
- Print: phase-by-phase summary, key insights, file manifest

---

## Tech Stack

| Library | Purpose |
|---|---|
| `bs4` | Data processing |
| `numpy` | Data processing |
| `pandas` | Data processing |
| `requests` | Data processing |

---

## Quick Start

```bash
git clone https://github.com/makino-p/data-pipeline-complete.git
cd data-pipeline-complete
pip install bs4 numpy pandas requests
python solution.py
```

## Dependencies

```bash
pip install bs4 numpy pandas requests
```

## Key Functions

- `scrape_quotes()`
- `fetch_team_data()`
- `generate_sales_data()`
- `clean_quotes()`
- `clean_authors()`
- `clean_sales()`
- `map_author_regions()`
- `enrich_data()`
- `analyze_tag_cooccurrence()`
- `calculate_region_correlation()`
- `generate_reports()`
- `main()`
- `get_sentiment()`

## Output Files

| File | Description |
|---|---|
| `.git` | Generated output |
| `authors_clean.csv` | Generated output |
| `final_report.xlsx` | Generated output |
| `insights.json` | Generated output |
| `quotes_clean.csv` | Generated output |
| `sales_clean.csv` | Generated output |
| `team_data.csv` | Generated output |

---

## Project Stats

- **Lines of code**: 362
- **Functions**: 14
- **Output files**: 7

---

## Skills Demonstrated

`ETL` `Web Scraping` `Pandas` `API Integration` `CSV`

---

## License

MIT
