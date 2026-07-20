import sqlite3

conn = sqlite3.connect("housing.db")
cursor = conn.cursor()

cursor.execute("DROP TABLE IF EXISTS predictions")

cursor.execute("""
CREATE TABLE predictions(
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    city TEXT,
    area INTEGER,
    bedrooms INTEGER,
    bathrooms INTEGER,
    age INTEGER,
    parking INTEGER,
    furnished INTEGER,
    predicted_price REAL,
    prediction_time TIMESTAMP DEFAULT CURRENT_TIMESTAMP
)
""")

conn.commit()
conn.close()

print("Database recreated successfully.")