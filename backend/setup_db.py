import sqlite3

conn = sqlite3.connect('honeypot.db')
cursor = conn.cursor()

# Create the main table for attacks
cursor.execute('''
CREATE TABLE IF NOT EXISTS attacks (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    timestamp DATETIME DEFAULT CURRENT_TIMESTAMP,
    ip_address TEXT NOT NULL,
    port INTEGER NOT NULL,
    country TEXT,
    latitude REAL,
    longitude REAL,
    data_received TEXT
)
''')

print("Database 'honeypot.db' and table 'attacks' created successfully.")
conn.commit()
conn.close()