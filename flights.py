
from connection import create_connection


def get_available_flights(source, destination, departure_date=None):

    con = create_connection()

    if con is None:
        print("Unable to connect to the database.")
        return []

    cursor = None

    try:
        cursor = con.cursor(dictionary=True)

        query = """
        SELECT
            flight_id,
            flight_number,
            source,
            destination,
            departure_time,
            arrival_time,
            price,
            available_seats
        FROM flights
        WHERE source = %s
        AND destination = %s
        AND available_seats > 0
        """

        values = [source.strip(), destination.strip()]

        if departure_date:
            query += " AND DATE(departure_time) = %s"
            values.append(departure_date)

        cursor.execute(query, tuple(values))

        flights = cursor.fetchall()

        return flights

    except Exception as e:
        print("Flight search error:", e)
        return []

    finally:
        if cursor:
            cursor.close()

        if con.is_connected():
            con.close()


# Existing command-line functionality
def search_flights():

    print("\n========== FLIGHT SEARCH ==========")

    source = input("Enter departure city: ").strip()
    destination = input("Enter destination city: ").strip()

    flights = get_available_flights(source, destination)

    if not flights:
        print("No flights available for this route.")
        return

    print("\nAvailable Flights:")

    for flight in flights:
        print("--------------------------------")
        print("Flight ID:", flight["flight_id"])
        print("Flight Number:", flight["flight_number"])
        print("Source:", flight["source"])
        print("Destination:", flight["destination"])
        print("Departure:", flight["departure_time"])
        print("Arrival:", flight["arrival_time"])
        print("Price:", flight["price"])
        print("Available Seats:", flight["available_seats"])
