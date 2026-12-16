
from connection import create_connection
from otp_service import send_otp, verify_otp


def register_passenger():

    print("\n========== PASSENGER REGISTRATION ==========")

    full_name = input("Enter your full name: ").strip()
    email = input("Enter your email: ").strip().lower()
    phone = input("Enter your phone number: ").strip()

    if not full_name or not email or not phone:
        print("All fields are required.")
        return

    # STEP 1: Check whether email already exists
    con = None
    cursor = None

    try:
        con = create_connection()

        if con is None:
            print("Unable to connect to database.")
            return

        cursor = con.cursor()

        cursor.execute(
            "SELECT passenger_id FROM passengers WHERE email = %s",
            (email,)
        )

        if cursor.fetchone():
            print("This email is already registered.")
            return

    except Exception as e:
        print("Database error:", e)
        return

    finally:
        if cursor:
            cursor.close()

        if con and con.is_connected():
            con.close()

    # STEP 2: Send and verify OTP
    print("\nSending verification OTP...")

    otp_data = send_otp(email)

    if otp_data is None:
        print("Unable to send OTP. Registration cancelled.")
        return

    print("OTP sent successfully!")

    verified = False

    for attempt in range(3):

        entered_otp = input("Enter the OTP received in your email: ")

        if verify_otp(otp_data, entered_otp):
            verified = True
            break

    if not verified:
        print("Email verification failed. Registration cancelled.")
        return

    # STEP 3: Reconnect and register passenger
    con = None
    cursor = None

    try:
        con = create_connection()

        if con is None:
            print("Unable to reconnect to database.")
            return

        cursor = con.cursor()

        # Check duplicate email again
        cursor.execute(
            "SELECT passenger_id FROM passengers WHERE email = %s",
            (email,)
        )

        if cursor.fetchone():
            print("This email has already been registered.")
            return

        query = """
        INSERT INTO passengers (full_name, email, phone)
        VALUES (%s, %s, %s)
        """

        values = (full_name, email, phone)

        cursor.execute(query, values)
        con.commit()

        print("\nPassenger registered successfully!")
        print("Passenger ID:", cursor.lastrowid)

    except Exception as e:
        if con and con.is_connected():
            con.rollback()

        print("Registration failed:", e)

    finally:
        if cursor:
            cursor.close()

        if con and con.is_connected():
            con.close()
