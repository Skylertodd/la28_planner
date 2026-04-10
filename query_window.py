import csv

with open('merged_schedule.csv', newline='', encoding='utf-8') as f:
    reader = csv.DictReader(f)
    rows = [r for r in reader if r['Games_Day'] in ['10','11','12','13','14','15']]

seen = set()
for r in rows:
    key = (r['Sport'], r['Date'], r['Session_Type'])
    if key not in seen:
        seen.add(key)
        min_p = r['Min_Price'] if r['Min_Price'] else 'free/NA'
        print(f"{r['Date']} | {r['Sport']:<35} | {r['Session_Type']:<15} | min ${min_p}")
