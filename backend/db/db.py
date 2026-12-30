import os
import mysql.connector
from dotenv import load_dotenv

load_dotenv()

con = None

try:
    con = mysql.connector.connect(
        host=os.getenv("DB_HOST", "127.0.0.1"),
        port=int(os.getenv("DB_PORT", "3306")),
        user=os.getenv("DB_USER", "root"),
        password=os.getenv("DB_PASSWORD", ""),
        database=os.getenv("DB_NAME", "team_api"),
    )

    if con.is_connected():
        print("MySQL connected successfully!")
        print("Terminal 1: hold the log")
        input()

except mysql.connector.Error as err:
    print(f"MySQL connection failed: {err}")

except KeyboardInterrupt:
    print("\nStopped by user.")

finally:
    if con is not None and con.is_connected():
        con.close()
        print("MySQL connection closed.")