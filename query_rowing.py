import csv

with open('merged_schedule.csv', newline='', encoding='utf-8') as f:
    reader = csv.DictReader(f)
    rows = [r for r in reader if r['Sport'] in ('Rowing', 'Rowing Coastal Beach Sprints')]

for r in rows:
    print(f"{r['Date']:<22} | {r['Session_Code']} | {r['Start_Time']}-{r['End_Time']} | {r['Session_Type']:<15} | {r['Session_Description']} | min ${r['Min_Price']}")
