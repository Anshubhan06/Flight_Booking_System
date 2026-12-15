from connection import create_connection


def view_booking_history():

    con = create_connection()

    if con is None:
        print("Unable to connect to database.")
        return

    cursor = None
    
    try:
        email = input("Enter your registered email: ").strip()

        if not email:
            print("Email cannot be empty.")
            return

        cursor = con.cursor()

        query = """
        SELECT passenger_id
        FROM passengers
        WHERE email = %s
        """

        cursor.execute(query, (email,))
        passenger = cursor.fetchone()

        if passenger is None:
            print("No passenger found with this email.")
            return

        passenger_id = passenger[0]
        
        query = """
        SELECT
            b.booking_reference,
            f.flight_number,
            f.source,
            f.destination,
            f.departure_time,
            b.seats_booked,
            b.total_amount,
            b.booking_status
        FROM bookings b
        INNER JOIN flights f
            ON b.flight_id = f.flight_id
        WHERE b.passenger_id = %s
        ORDER BY b.booking_date DESC
        """

        cursor.execute(query, (passenger_id,))
        bookings = cursor.fetchall()
        
        if not bookings:
            print("\nNo booking history found.")
            return

        print("\n========== YOUR BOOKING HISTORY ==========")

        for booking in bookings:
            print("\nBooking Reference:", booking[0])
            print("Flight Number:", booking[1])
            print("Route:", booking[2], "->", booking[3])
            print("Departure:", booking[4])
            print("Seats Booked:", booking[5])
            print("Total Amount: ₹", booking[6])
            print("Status:", booking[7])
            print("------------------------------------------")
            
    except Exception as e:
        print("Unable to retrieve booking history:", e)

    finally:
        if cursor is not None:
            cursor.close()

        con.close()
        
        