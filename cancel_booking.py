from connection import create_connection


def cancel_booking():

    con = create_connection()

    if con is None:
        print("Unable to connect to database.")
        return

    cursor = None
    
    try:
        email = input("Enter your registered email: ").strip()
        booking_reference = input("Enter your booking reference: ").strip()

        if not email or not booking_reference:
            print("Email and booking reference cannot be empty.")
            return

        cursor = con.cursor()
        
        con.start_transaction()

        query = """
        SELECT b.booking_id, b.flight_id, b.seats_booked, b.booking_status
        FROM bookings b
        INNER JOIN passengers p
        ON b.passenger_id = p.passenger_id
        WHERE p.email = %s
        AND b.booking_reference = %s
        FOR UPDATE
        """

        cursor.execute(query, (email, booking_reference))
        booking = cursor.fetchone()

        if booking is None:
            print("Booking not found for this email.")
            con.rollback()
            return
        
        booking_id = booking[0]
        flight_id = booking[1]
        seats_booked = booking[2]
        booking_status = booking[3]

        if booking_status == "cancelled":
            print("This booking has already been cancelled.")
            con.rollback()
            return
        
        query = """
        UPDATE bookings
        SET booking_status = 'cancelled'
        WHERE booking_id = %s
        """

        cursor.execute(query, (booking_id,))
        
        query = """
        UPDATE flights
        SET available_seats = available_seats + %s
        WHERE flight_id = %s
        """

        cursor.execute(query, (seats_booked, flight_id))
        
        con.commit()

        print("\n========== CANCELLATION SUCCESSFUL ==========")
        print("Booking Reference:", booking_reference)
        print("Seats Restored:", seats_booked)
        print("Booking Status: Cancelled")
        print("=============================================")
        
    except Exception as e:
        con.rollback()
        print("Cancellation failed:", e)

    finally:
        if cursor is not None:
            cursor.close()

        con.close()