
from connection import create_connection


def get_web_booking_history(passenger_id):

    con = create_connection()

    if con is None:
        raise RuntimeError("Unable to connect to database.")

    cursor = None

    try:
        cursor = con.cursor(dictionary=True)

        query = """
        SELECT
            b.booking_reference,
            f.flight_number,
            f.source,
            f.destination,
            f.departure_time,
            b.seats_booked,
            b.total_amount,
            b.booking_status,
            b.booking_date
        FROM bookings b
        INNER JOIN flights f
            ON b.flight_id = f.flight_id
        WHERE b.passenger_id = %s
        ORDER BY b.booking_date DESC
        """

        cursor.execute(query, (passenger_id,))

        bookings = cursor.fetchall()

        return bookings

    except Exception as e:
        print("Booking history error:", e)
        raise

    finally:
        if cursor:
            cursor.close()

        if con.is_connected():
            con.close()
