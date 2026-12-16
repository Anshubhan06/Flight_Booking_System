
import smtplib
import os
from email.message import EmailMessage
from dotenv import load_dotenv
from pathlib import Path

# Load environment variables
env_path = Path(__file__).resolve().parent / ".env"
load_dotenv(dotenv_path=env_path, override=True)


def send_email(receiver_email, subject, body):

    sender_email = os.getenv("EMAIL_ADDRESS", "").strip()
    app_password = os.getenv("EMAIL_APP_PASSWORD", "").replace(" ", "").strip()

    if not sender_email or not app_password:
        print("Email credentials are missing in .env")
        return False

    message = EmailMessage()
    message["From"] = sender_email
    message["To"] = receiver_email
    message["Subject"] = subject
    message.set_content(body)

    
    try:
        with smtplib.SMTP("smtp.gmail.com", 587, timeout=30) as server:
            

            print("1. Connected to Gmail")

            server.ehlo()
            print("2. EHLO successful")

            server.starttls()
            print("3. TLS encryption successful")

            server.ehlo()
            print("4. Secure EHLO successful")

            server.login(sender_email, app_password)
            print("5. Gmail authentication successful")

            server.send_message(message)
            print("6. Email sent successfully")

        return True

    except Exception as e:
        print("Email sending failed:", repr(e))
        return False
