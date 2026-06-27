import sqlite3

conn = sqlite3.connect("content_intelligence.db")
cursor = conn.cursor()

cursor.execute("PRAGMA table_info(content_analysis)")

for column in cursor.fetchall():
    print(column)

conn.close()