from connection import create_connection


def cancel_web_booking(passenger_id, booking_reference):

    booking_reference = booking_reference.strip()

    if not booking_reference:
        return False, "Booking reference cannot be empty."

    con = create_connection()

    if con is None:
        return False, "Unable to connect to database."

    cursor = None

    try:
        con.start_transaction()
        cursor = con.cursor(dictionary=True)

        # Step 1: Find the booking belonging to this passenger
        cursor.execute(
            """
            SELECT flight_id, seats_booked, booking_status
            FROM bookings
            WHERE booking_reference = %s
              AND passenger_id = %s
            FOR UPDATE
            """,
            (booking_reference, passenger_id)
        )

        booking = cursor.fetchone()

        if booking is None:
            con.rollback()
            return False, "Booking not found."

        # Step 2: Check whether it is already cancelled
        if booking["booking_status"].lower() == "cancelled":
            con.rollback()
            return False, "This booking has already been cancelled."

        flight_id = booking["flight_id"]
        seats_booked = booking["seats_booked"]

        # Step 3: Update booking status
        cursor.execute(
            """
            UPDATE bookings
            SET booking_status = 'Cancelled'
            WHERE booking_reference = %s
              AND passenger_id = %s
            """,
            (booking_reference, passenger_id)
        )

        # Step 4: Restore available seats
        cursor.execute(
            """
            UPDATE flights
            SET available_seats = available_seats + %s
            WHERE flight_id = %s
            """,
            (seats_booked, flight_id)
        )

        # Step 5: Save both changes
        con.commit()

        return True, "Your booking has been cancelled successfully."

    except Exception as e:
        con.rollback()
        print("Cancellation error:", e)
        return False, "Unable to cancel booking. Please try again."

    finally:
        if cursor:
            cursor.close()

        if con.is_connected():
            con.close()