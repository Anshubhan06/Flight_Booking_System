from connection import create_connection

def search_flights():
    con = create_connection()
    source = input("Enter departure city: ").strip()
    destination = input("Enter destination city: ").strip()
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
    values = (source, destination)
    cursor = con.cursor()
    cursor.execute(query, values)
    flights = cursor.fetchall()
    
    if not flights:
        print("No flights available for this route.")
        return
    
    print("\nAvailable Flights:")

    for flight in flights:
        print("--------------------------------")
        print("Flight ID:", flight[0])
        print("Flight Number:", flight[1])
        print("Source:", flight[2])
        print("Destination:", flight[3])
        print("Departure:", flight[4])
        print("Arrival:", flight[5])
        print("Price:", flight[6])
        print("Available Seats:", flight[7])
        
    cursor.close()
    con.close()
    
    
    if con is None:
        print("Unable to connect to the database.")
        return