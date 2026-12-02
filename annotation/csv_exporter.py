import csv
def export_csv(path, rows):
 rows=list(rows); path.parent.mkdir(parents=True,exist_ok=True)
 with path.open('w',newline='',encoding='utf8') as f:
  writer=csv.DictWriter(f,fieldnames=sorted({k for r in rows for k in r}) if rows else ['video_id']);writer.writeheader();writer.writerows(rows)
