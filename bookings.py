
from connection import create_connection
import uuid


def book_flight():
    con = create_connection()

    if con is None:
        print("Unable to connect to database.")
        return

    cursor = None

    try:
        # Step 1: Take booking details
        passenger_id = int(input("Enter Passenger ID: "))
        flight_id = int(input("Enter Flight ID: "))
        seats_booked = int(input("Enter number of seats to book: "))

        if seats_booked <= 0:
            print("Please enter at least 1 seat.")
            return

        # Step 2: Start transaction
        con.start_transaction()
        cursor = con.cursor()

        # Step 3: Check passenger existence
        query = """
        SELECT passenger_id
        FROM passengers
        WHERE passenger_id = %s
        """

        cursor.execute(query, (passenger_id,))
        passenger = cursor.fetchone()

        if passenger is None:
            print("Passenger not found. Please register first.")
            con.rollback()
            return

        # Step 4: Retrieve and lock selected flight
        query = """
        SELECT flight_id, flight_number, price, available_seats
        FROM flights
        WHERE flight_id = %s
        FOR UPDATE
        """

        cursor.execute(query, (flight_id,))
        flight = cursor.fetchone()

        if flight is None:
            print("Flight not found.")
            con.rollback()
            return

        # Step 5: Check seat availability
        flight_number = flight[1]
        price = flight[2]
        available_seats = flight[3]

        if seats_booked > available_seats:
            print("Sorry, not enough seats available.")
            con.rollback()
            return

        # Step 6: Calculate total amount and generate reference
        total_amount = price * seats_booked
        booking_reference = str(uuid.uuid4())

        # Step 7: Insert booking into bookings table
        query = """
        INSERT INTO bookings
        (booking_reference, passenger_id, flight_id,
         seats_booked, total_amount)
        VALUES (%s, %s, %s, %s, %s)
        """

        values = (
            booking_reference,
            passenger_id,
            flight_id,
            seats_booked,
            total_amount
        )

        cursor.execute(query, values)

        # Step 8: Update available seats
        query = """
        UPDATE flights
        SET available_seats = available_seats - %s
        WHERE flight_id = %s
        """

        values = (seats_booked, flight_id)
        cursor.execute(query, values)

        # Step 9: Save transaction
        con.commit()

        print("\n========== BOOKING SUCCESSFUL ==========")
        print("Flight Number:", flight_number)
        print("Booking Reference:", booking_reference)
        print("Passenger ID:", passenger_id)
        print("Seats Booked:", seats_booked)
        print("Total Amount: ₹", total_amount)
        print("========================================")

    except ValueError:
        con.rollback()
        print("Invalid input. Please enter numeric IDs and seat count.")

    except Exception as e:
        con.rollback()
        print("Booking failed:", e)

    finally:
        if cursor is not None:
            cursor.close()

        con.close()
