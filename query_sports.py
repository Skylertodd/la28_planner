import csv

target_sports = {'Climbing', 'Rowing Coastal Beach Sprints', 'Taekwondo', 'Beach Volleyball'}
target_days = ['10','11','12','13','14','15']

with open('merged_schedule.csv', newline='', encoding='utf-8') as f:
    reader = csv.DictReader(f)
    rows = [r for r in reader if r['Sport'] in target_sports and r['Games_Day'] in target_days]

for r in rows:
    print(f"{r['Date']:<22} | {r['Sport']:<35} | {r['Session_Code']} | {r['Start_Time']}-{r['End_Time']} | {r['Session_Type']:<15} | {r['Session_Description'][:60]} | min ${r['Min_Price']} max ${r['Max_Price']}")
