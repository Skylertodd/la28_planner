import pdfplumber
import csv
import re

def extract_schedule(pdf_path, out_csv):
    rows = []
    headers = ["Sport", "Venue", "Zone", "Session_Code", "Date", "Games_Day", "Session_Type", "Session_Description", "Start_Time", "End_Time"]

    with pdfplumber.open(pdf_path) as pdf:
        for page in pdf.pages:
            tables = page.extract_tables()
            for table in tables:
                for row in table:
                    if not row or not row[0]:
                        continue
                    # Skip header rows
                    if row[0] and row[0].strip().lower() in ("sport", ""):
                        continue
                    # Clean cells
                    cleaned = [c.replace("\n", " ").strip() if c else "" for c in row]
                    # Expect at least 10 columns
                    if len(cleaned) >= 10 and cleaned[3] and re.match(r'^[A-Z]{2,5}\d{2,3}[A-Z]?$', cleaned[3].strip()):
                        rows.append(cleaned[:10])

    with open(out_csv, "w", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        writer.writerow(headers)
        writer.writerows(rows)

    print(f"Extracted {len(rows)} rows to {out_csv}")

extract_schedule("LA28OlympicGamesCompetitionScheduleByEventV3.0.pdf", "schedule.csv")
