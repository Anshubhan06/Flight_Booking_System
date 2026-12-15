from passenger import register_passenger
from flights import search_flights
from bookings import book_flight
from booking_history import view_booking_history
from cancel_booking import cancel_booking




def main_menu():
    while True:
        print("\n---------------FLIGHT_BOOKING_SYSTEM---------------")
        print("1. Register Passenger")
        print("2. Search Flights")
        print("3. Book Flight")
        print("4. Cancel Booking")
        print("5. View Booking History")
        print("6. Exit")
        
        choice = input("\n Enter your choice:")
        
        if choice == '1':
            print("Passenger registration selected.")
            register_passenger()
            
        elif choice == '2':
            print("Flight search selected.")
            search_flights()
            
            
        elif choice == '3':
            print("Flight booking selected.")
            book_flight()
            
        elif choice == '4':
            print("Booking cancellation selected.")
            cancel_booking()
            
        elif choice == '5':
            print("Viewing booking history selected.")
            view_booking_history()
            
        elif choice == '6':
            print("thank You for using our system.")
            break
        
        else:
            print("Invalid choice. Please try again.")
            
if __name__ == "__main__":
    main_menu()
    