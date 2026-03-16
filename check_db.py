import sqlite3

c = sqlite3.connect('db.sqlite3')
tables = c.execute("SELECT name FROM sqlite_master WHERE type='table'").fetchall()
print("Tables:", [t[0] for t in tables])

for t in tables:
    name = t[0]
    if 'ocorrencia' in name.lower() and 'policial' in name.lower():
        print(f"Table {name} contains:")
        rows = c.execute(f"SELECT * FROM {name} LIMIT 5").fetchall()
        for r in rows:
            print("  ", r)
