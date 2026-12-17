
from flask import Flask, render_template, request, session, redirect, url_for
from dotenv import load_dotenv
from pathlib import Path
import os

from flights import get_available_flights
from web_passenger import start_web_registration, verify_web_registration
from web_booking import create_web_booking
from connection import create_connection
from web_booking_history import get_web_booking_history
from web_cancel_booking import cancel_web_booking
from web_login import start_web_login, verify_web_login

# Load environment variables
env_path = Path(__file__).resolve().parent / ".env"
load_dotenv(dotenv_path=env_path, override=True)


app = Flask(__name__)

# Flask session security
app.secret_key = os.getenv("SECRET_KEY")

if not app.secret_key:
    raise RuntimeError("SECRET_KEY is missing from .env")


# ==========================================
# HOME PAGE
# ==========================================

@app.route("/")
def home():
    return render_template("index.html")


# ==========================================
# FLIGHT SEARCH
# ==========================================

@app.route("/search", methods=["POST"])
def search():

    source = request.form.get("source", "").strip()
    destination = request.form.get("destination", "").strip()
    departure_date = request.form.get("date", "").strip()

    if not source or not destination or not departure_date:
        return "Please fill in all search fields.", 400

    flights = get_available_flights(
        source,
        destination,
        departure_date
    )

    return render_template(
        "flights.html",
        flights=flights,
        source=source,
        destination=destination,
        departure_date=departure_date
    )


# ==========================================
# PASSENGER REGISTRATION
# ==========================================

@app.route("/register", methods=["GET", "POST"])
def register():

    if request.method == "GET":

        if session.get("passenger_id"):
            return redirect(url_for("home"))

        return render_template("register.html", otp_sent=False)

    full_name = request.form.get("full_name", "")
    email = request.form.get("email", "")
    phone = request.form.get("phone", "")

    success, result = start_web_registration(
        full_name,
        email,
        phone
    )

    if not success:
        return render_template(
            "register.html",
            otp_sent=False,
            message=result
        )

    return render_template(
        "register.html",
        otp_sent=True,
        registration_token=result,
        message="OTP sent successfully! Please check your email."
    )


# ==========================================
# OTP VERIFICATION
# ==========================================

@app.route("/verify-registration", methods=["POST"])
def verify_registration():

    registration_token = request.form.get("registration_token", "")
    entered_otp = request.form.get("otp", "")

    success, result = verify_web_registration(
        registration_token,
        entered_otp
    )

    if success:

        # Clear any previous session
        session.clear()

        # Store verified passenger details
        session["passenger_id"] = result["passenger_id"]
        session["passenger_name"] = result["passenger_name"]
        session["email"] = result["email"]

        return render_template(
            "register.html",
            registered=True,
            message="You have successfully registered with SkyBook!"
        )

    return render_template(
        "register.html",
        otp_sent=True,
        registration_token=registration_token,
        message=result
    )


# ==========================================
# LOGOUT
# ==========================================

@app.route("/logout")
def logout():

    session.clear()

    return redirect(url_for("home"))


# ==========================================
# BOOKING PAGE
# ==========================================

@app.route("/booking-page", methods=["POST"])
def booking_page():

    if not session.get("passenger_id"):
        return redirect(url_for("register"))

    flight_id = request.form.get("flight_id", "")

    try:
        flight_id = int(flight_id)

        if flight_id <= 0:
            return "Invalid flight ID.", 400

    except (ValueError, TypeError):
        return "Invalid flight ID.", 400

    con = create_connection()

    if con is None:
        return "Database connection failed.", 500

    cursor = None

    try:
        cursor = con.cursor(dictionary=True)

        cursor.execute(
            """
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
            WHERE flight_id = %s
            """,
            (flight_id,)
        )

        flight = cursor.fetchone()

        if flight is None:
            return "Flight not found.", 404

        if flight["available_seats"] <= 0:
            return "Sorry, this flight is fully booked.", 400

        return render_template(
            "booking.html",
            flight=flight
        )

    except Exception as e:
        print("Booking page error:", e)
        return "Unable to load booking page.", 500

    finally:
        if cursor:
            cursor.close()

        if con.is_connected():
            con.close()


# ==========================================
# CONFIRM BOOKING
# ==========================================

@app.route("/book", methods=["POST"])
def book():

    if not session.get("passenger_id"):
        return redirect(url_for("register"))

    flight_id = request.form.get("flight_id", "")
    seats_booked = request.form.get("seats_booked", "")

    success, result = create_web_booking(
        session["email"],
        flight_id,
        seats_booked
    )

    if success:
        return render_template(
            "booking_success.html",
            booking=result
        )

    return render_template(
        "booking_error.html",
        message=result
    )

# ==========================================
# MY BOOKINGS
# ==========================================

@app.route("/my-bookings")
def my_bookings():

    if not session.get("passenger_id"):
        return redirect(url_for("register"))

    try:
        bookings = get_web_booking_history(session["passenger_id"])

        return render_template(
            "my_bookings.html",
            bookings=bookings,
            cancellation_message=request.args.get("cancellation_message")
        )

    except Exception as e:
        print("My bookings page error:", e)
        return "Unable to retrieve booking history.", 500
    
@app.route("/cancel-booking", methods=["POST"])
def cancel_booking():

    if not session.get("passenger_id"):
        return redirect(url_for("register"))

    booking_reference = request.form.get("booking_reference", "")

    success, message = cancel_web_booking(
        session["passenger_id"],
        booking_reference
    )

    return redirect(
        url_for("my_bookings", cancellation_message=message)
    )

@app.route("/login", methods=["GET", "POST"])
def login():

    if request.method == "GET":

        if session.get("passenger_id"):
            return redirect(url_for("home"))

        return render_template("login.html", otp_sent=False)

    email = request.form.get("email", "").strip()

    success, result = start_web_login(email)

    if not success:
        return render_template(
            "login.html",
            otp_sent=False,
            message=result
        )

    return render_template(
        "login.html",
        otp_sent=True,
        login_token=result,
        message="OTP sent successfully. Please check your email."
    )


@app.route("/verify-login", methods=["POST"])
def verify_login():

    login_token = request.form.get("login_token", "")
    entered_otp = request.form.get("otp", "")

    success, result = verify_web_login(login_token, entered_otp)

    if success:

        session.clear()

        session["passenger_id"] = result["passenger_id"]
        session["passenger_name"] = result["passenger_name"]
        session["email"] = result["email"]

        return redirect(url_for("home"))

    return render_template(
        "login.html",
        otp_sent=True,
        login_token=login_token,
        message=result
    )

# ==========================================
# RUN APPLICATION
# ==========================================

if __name__ == "__main__":
    app.run(debug=True)
