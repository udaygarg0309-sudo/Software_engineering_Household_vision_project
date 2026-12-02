import sqlite3
def create_database(path):
 con=sqlite3.connect(path);con.execute('CREATE TABLE IF NOT EXISTS runs (video_id TEXT PRIMARY KEY, report_json TEXT)');return con
