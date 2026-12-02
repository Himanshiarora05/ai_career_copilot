import csv

with open('flagged_review.csv', encoding='utf-8') as f:
    rows = list(csv.DictReader(f))

for i, r in enumerate(rows):
    res_path = r['resume']
    with open(res_path, encoding='utf-8') as rf:
        res_text = rf.read()
    print(f'=== ROW {i+1} ===')
    print(f'Resume: {res_path}')
    print(f'Flags: {r["flags"]}')
    print(f'Original: {r["original"].strip()}')
    print(f'Improved: {r["improved"].strip()}')
    flags_list = [fl.strip() for fl in r['flags'].split(';')]
    for fl in flags_list:
        val = fl.split(':')[-1].strip().lower()
        in_res = val in res_text.lower()
        print(f'  Flag value "{val}" present in resume text? {in_res}')
    print()
