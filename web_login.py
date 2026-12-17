
from connection import create_connection
from otp_service import send_otp, verify_otp
import secrets


pending_logins = {}


def start_web_login(email):

    email = email.strip().lower()

    if not email:
        return False, "Please enter your registered email."

    con = create_connection()

    if con is None:
        return False, "Unable to connect to database."

    cursor = None

    try:
        cursor = con.cursor(dictionary=True)

        # Step 1: Check whether passenger exists
        cursor.execute(
            """
            SELECT passenger_id, full_name, email
            FROM passengers
            WHERE email = %s
            """,
            (email,)
        )

        passenger = cursor.fetchone()

        if passenger is None:
            return False, "No account found. Please register first."

        # Step 2: Generate and send OTP
        otp_data = send_otp(email)

        if not otp_data:
            return False, "Unable to send OTP. Please try again."

        # Step 3: Generate login token
        login_token = secrets.token_urlsafe(32)

        pending_logins[login_token] = {
            "passenger_id": passenger["passenger_id"],
            "passenger_name": passenger["full_name"],
            "email": passenger["email"],
            "otp_data": otp_data
        }

        return True, login_token

    except Exception as e:
        print("Login error:", e)
        return False, "Something went wrong. Please try again."

    finally:
        if cursor:
            cursor.close()

        if con.is_connected():
            con.close()


def verify_web_login(login_token, entered_otp):

    login = pending_logins.get(login_token)

    if login is None:
        return False, "Login session expired. Please request a new OTP."

    # Step 1: Verify OTP
    if not verify_otp(login["otp_data"], entered_otp):
        return False, "Invalid or expired OTP."

    # Step 2: Create passenger session details
    passenger_details = {
        "passenger_id": login["passenger_id"],
        "passenger_name": login["passenger_name"],
        "email": login["email"]
    }

    # Step 3: Remove used login token
    pending_logins.pop(login_token, None)

    return True, passenger_details
