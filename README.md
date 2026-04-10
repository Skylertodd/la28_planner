# LA28 Olympics Ticket Planner

A static, single-file web app for browsing and planning LA28 Olympic Games sessions with rough ticket pricing estimates.

## What it does

- Search all competition sessions by sport, venue, zone, date, price, or keyword
- Add sessions to a personal itinerary that persists in your browser via localStorage
- Plan by day with sessions grouped by location and sorted by time
- Select ticket tier per event and see per-person and group cost estimates
- Links out to Google Maps directions for multi-venue days

## ⚠️ Disclaimer

**This tool is for rough planning purposes only. Treat all data as approximate.**

- **Schedule data** is sourced from the official *LA28 Competition Schedule by Event v3.0 (as of March 16, 2026)*. It is a static snapshot and will not reflect any updates, changes, or cancellations made after that date.
- **Ticket prices** are crowdsourced estimates — not official LA28 pricing. They may be wrong, outdated, or missing entirely for some events. Do not use them to budget anything important.
- Start/end times, venues, and session formats are all subject to change by the organizing committee at any time.
- This is a personal planning aid, not an official LA28 product. It has no affiliation with the LA28 Organizing Committee or the IOC.

In short: this gets you in the ballpark. Verify everything against [la28.org](https://la28.org) before spending any money.

## How to run

Requires Python 3 and `pdfplumber`:

```bash
pip install pdfplumber
python extract_schedule.py   # extracts schedule from PDF -> schedule.csv
python build_site.py         # merges data and builds index.html
```

Then just open `index.html` in a browser. No server needed.

## Built with

100% vibe coded for free using [Kiro](https://kiro.dev) — an AI-powered IDE that took this from "I have a PDF and a CSV" to a fully functional itinerary planner in a single session. No boilerplate, no Stack Overflow, no suffering. Just vibes.

## Files

| File | Description |
|------|-------------|
| `index.html` | The built app — open this in a browser |
| `build_site.py` | Merges schedule + prices and generates index.html |
| `extract_schedule.py` | Extracts schedule table from the PDF into schedule.csv |
| `schedule.csv` | Extracted competition schedule |
| `merged_schedule.csv` | Schedule joined with pricing data |
| `LA28 Ticket Prices - Ticket Prices.csv` | Crowdsourced ticket price estimates |
| `LA28OlympicGamesCompetitionScheduleByEventV3.0.pdf` | Source schedule PDF |
