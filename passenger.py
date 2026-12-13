
import mysql.connector
from dotenv import load_dotenv
import os

load_dotenv()

def register_passenger():

    try:
        con = mysql.connector.connect(
            host=os.getenv("DB_HOST"),
            user=os.getenv("DB_USER"),
            password=os.getenv("DB_PASSWORD"),
            database=os.getenv("DB_NAME")
        )

        cursor = con.cursor()
        
        print("Connected database:", con.database)
        cursor.execute("SELECT DATABASE()")
        print("MySQL server database:", cursor.fetchone())

        print("\n========== PASSENGER REGISTRATION ==========")

        full_name = input("Enter your full name: ")
        email = input("Enter your email: ")
        phone = input("Enter your phone number: ")

        query = """
        INSERT INTO passengers (full_name, email, phone)
        VALUES (%s, %s, %s)
        """

        values = (full_name, email, phone)

        cursor.execute(query, values)
        con.commit()

        print("\nPassenger registered successfully!")
        print("Passenger ID:", cursor.lastrowid)

    except mysql.connector.Error as e:
        print("Database error:", e)

    except ValueError:
        print("Please enter a valid phone number.")

    finally:
        if 'cursor' in locals():
            cursor.close()

        if 'con' in locals() and con.is_connected():
            con.close()
