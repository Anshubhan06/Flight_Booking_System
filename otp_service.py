
import secrets
import time
import hashlib

from email_service import send_email

last_otp_sent = {}

COOLDOWN = 60


def generate_otp():
    return str(secrets.randbelow(900000) + 100000)


def hash_otp(otp):
    return hashlib.sha256(otp.encode()).hexdigest()


def send_otp(receiver_email):

    receiver_email = receiver_email.strip().lower()
    current_time = time.time()

    if receiver_email in last_otp_sent:

        elapsed = current_time - last_otp_sent[receiver_email]

        if elapsed < COOLDOWN:
            remaining = int(COOLDOWN - elapsed) + 1
            print(f"Please wait {remaining} seconds before requesting another OTP.")
            return None

    otp = generate_otp()
    otp_hash = hash_otp(otp)

    subject = "Flight Booking System - Email Verification"

    body = f"""
Hello,

Your email verification OTP is: {otp}

This OTP is valid for 5 minutes.
Do not share it with anyone.

Regards,
Flight Booking System
"""

    if send_email(receiver_email, subject, body):

        last_otp_sent[receiver_email] = current_time

        return {
            "otp_hash": otp_hash,
            "expiry": current_time + 300,
            "attempts": 0,
            "verified": False
        }

    return None


def verify_otp(otp_data, entered_otp):

    if otp_data is None:
        print("No active OTP found.")
        return False

    if otp_data["verified"]:
        print("OTP has already been used.")
        return False

    if time.time() > otp_data["expiry"]:
        print("OTP has expired. Please request a new one.")
        return False

    if otp_data["attempts"] >= 3:
        print("Maximum attempts exceeded.")
        return False

    entered_hash = hash_otp(entered_otp.strip())

    if not secrets.compare_digest(
        otp_data["otp_hash"], entered_hash
    ):
        otp_data["attempts"] += 1
        print(
            "Incorrect OTP. Attempts remaining:",
            3 - otp_data["attempts"]
        )
        return False

    otp_data["verified"] = True
    print("Email verified successfully!")
    return True
