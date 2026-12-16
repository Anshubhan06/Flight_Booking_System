
from otp_service import send_otp

email = input("Enter your email: ")

print("\nFirst OTP request:")
otp1 = send_otp(email)

print("\nSecond OTP request:")
otp2 = send_otp(email)

print("\nFirst request successful:", otp1 is not None)
print("Second request blocked:", otp2 is None)
