import mysql.connector
from dotenv import load_dotenv
import os

from pathlib import Path

env_path = Path(__file__).resolve().parent / ".env"
load_dotenv(dotenv_path=env_path, override=True)

try:
    con = mysql.connector.connect(
        host=os.getenv("DB_HOST"),
        port=3306,
        user=os.getenv("DB_USER"),
        password=os.getenv("DB_PASSWORD"),
        database=os.getenv("DB_NAME")
    )

    print("Python connected to MySQL successfully!")
    print("Database:", con.database)

    cursor = con.cursor()
    cursor.execute("SHOW TABLES")

    print("\nTables in our database:")
    for table in cursor.fetchall():
        print(table[0])

    cursor.close()
    con.close()

except mysql.connector.Error as e:
    print("Connection failed:", e)