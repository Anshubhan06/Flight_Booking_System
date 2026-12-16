
from email_service import send_email

receiver_email = input("Enter your own email address: ")

result = send_email(
    receiver_email,
    "Flight Booking System - Test Email",
    "This is a test email from my Flight Booking System."
)

if result:
    print("Email test passed!")
else:
    print("Email test failed.")
