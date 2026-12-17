
from connection import create_connection
import uuid


def create_web_booking(email, flight_id, seats_booked):

    email = email.strip().lower()

    try:
        flight_id = int(flight_id)
        seats_booked = int(seats_booked)

        if flight_id <= 0 or seats_booked <= 0:
            return False, "Please enter valid flight and seat details."

    except (ValueError, TypeError):
        return False, "Invalid flight or seat information."

    con = create_connection()

    if con is None:
        return False, "Unable to connect to database."

    cursor = None

    try:
        con.start_transaction()
        cursor = con.cursor()

        # STEP 1: Find passenger using email
        cursor.execute(
            """
            SELECT passenger_id, full_name
            FROM passengers
            WHERE email = %s
            """,
            (email,)
        )

        passenger = cursor.fetchone()

        if passenger is None:
            con.rollback()
            return False, "Passenger not found. Please register first."

        passenger_id = passenger[0]
        passenger_name = passenger[1]

        # STEP 2: Retrieve and lock flight
        cursor.execute(
            """
            SELECT flight_id, flight_number, source, destination,
                   departure_time, arrival_time, price, available_seats
            FROM flights
            WHERE flight_id = %s
            FOR UPDATE
            """,
            (flight_id,)
        )

        flight = cursor.fetchone()

        if flight is None:
            con.rollback()
            return False, "Selected flight does not exist."

        flight_number = flight[1]
        source = flight[2]
        destination = flight[3]
        departure_time = flight[4]
        arrival_time = flight[5]
        price = flight[6]
        available_seats = flight[7]

        # STEP 3: Check seat availability
        if seats_booked > available_seats:
            con.rollback()
            return False, f"Only {available_seats} seats are available."

        # STEP 4: Calculate fare
        total_amount = price * seats_booked

        # STEP 5: Generate booking reference
        booking_reference = str(uuid.uuid4())

        # STEP 6: Insert booking
        cursor.execute(
            """
            INSERT INTO bookings
            (booking_reference, passenger_id, flight_id,
             seats_booked, total_amount)
            VALUES (%s, %s, %s, %s, %s)
            """,
            (
                booking_reference,
                passenger_id,
                flight_id,
                seats_booked,
                total_amount
            )
        )

        # STEP 7: Update available seats
        cursor.execute(
            """
            UPDATE flights
            SET available_seats = available_seats - %s
            WHERE flight_id = %s
            """,
            (seats_booked, flight_id)
        )

        # STEP 8: Commit transaction
        con.commit()

        booking_details = {
            "booking_reference": booking_reference,
            "passenger_name": passenger_name,
            "flight_number": flight_number,
            "source": source,
            "destination": destination,
            "departure_time": departure_time,
            "arrival_time": arrival_time,
            "seats_booked": seats_booked,
            "total_amount": total_amount
        }

        return True, booking_details

    except Exception as e:
        con.rollback()
        print("Web booking error:", e)
        return False, "Booking failed. Please try again."

    finally:
        if cursor:
            cursor.close()

        if con.is_connected():
            con.close()
