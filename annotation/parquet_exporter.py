def export_hands(path,rows):
 try:
  import pyarrow as pa,pyarrow.parquet as pq
  path.parent.mkdir(parents=True,exist_ok=True); pq.write_table(pa.Table.from_pylist(rows),path); return True
 except ImportError: return False
