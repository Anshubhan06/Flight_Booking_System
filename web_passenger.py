
from connection import create_connection
from otp_service import send_otp, verify_otp
import secrets

# Temporary storage for pending registrations
pending_registrations = {}


def start_web_registration(full_name, email, phone):

    full_name = full_name.strip()
    email = email.strip().lower()
    phone = phone.strip()

    if not full_name or not email or not phone:
        return False, "All fields are required."

    con = None
    cursor = None

    try:
        con = create_connection()

        if con is None:
            return False, "Unable to connect to database."

        cursor = con.cursor()

        cursor.execute(
            "SELECT passenger_id FROM passengers WHERE email = %s",
            (email,)
        )

        if cursor.fetchone():
            return False, "This email is already registered."

    except Exception as e:
        print("Database error:", e)
        return False, "Database error. Please try again."

    finally:
        if cursor:
            cursor.close()

        if con and con.is_connected():
            con.close()

    # Send OTP
    otp_data = send_otp(email)

    if otp_data is None:
        return False, "Unable to send OTP. Please try again later."

    registration_token = secrets.token_urlsafe(32)

    pending_registrations[registration_token] = {
        "full_name": full_name,
        "email": email,
        "phone": phone,
        "otp_data": otp_data
    }

    return True, registration_token


def verify_web_registration(registration_token, entered_otp):

    registration = pending_registrations.get(registration_token)

    if registration is None:
        return False, "Registration session expired. Please register again."

    otp_data = registration["otp_data"]

    if not verify_otp(otp_data, entered_otp):
        return False, "Invalid or expired OTP. Please try again."

    con = None
    cursor = None

    try:
        con = create_connection()

        if con is None:
            return False, "Unable to connect to database."

        cursor = con.cursor()

        cursor.execute(
            "SELECT passenger_id FROM passengers WHERE email = %s",
            (registration["email"],)
        )

        if cursor.fetchone():
            pending_registrations.pop(registration_token, None)
            return False, "This email has already been registered."

        query = """
        INSERT INTO passengers (full_name, email, phone)
        VALUES (%s, %s, %s)
        """

        values = (
            registration["full_name"],
            registration["email"],
            registration["phone"]
        )

        cursor.execute(query, values)
        con.commit()

        passenger_id = cursor.lastrowid

        # Prepare passenger details for Flask session
        passenger_details = {
            "passenger_id": passenger_id,
            "passenger_name": registration["full_name"],
            "email": registration["email"]
        }

        pending_registrations.pop(registration_token, None)

        return True, passenger_details

    except Exception as e:

        if con and con.is_connected():
            con.rollback()

        print("Registration error:", e)

        return False, "Registration failed. Please try again."

    finally:
        if cursor:
            cursor.close()

        if con and con.is_connected():
            con.close()
