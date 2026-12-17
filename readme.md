# SkyBook – Flight Booking System

SkyBook is a Python-based flight booking application built using Flask and MySQL. It allows users to register, log in through email OTP verification, search flights, book seats, view booking history, and cancel bookings.

## Features

- Passenger registration with email OTP verification
- Passenger login with email OTP verification
- Flight search by source, destination, and departure date
- Flight booking with automatic fare calculation
- Seat availability validation
- Booking history
- Booking cancellation with seat restoration
- Passenger-specific booking access
- MySQL database integration
- Transaction handling to maintain booking consistency
- CLI-based booking functionality

## Technologies Used

- Python
- Flask
- MySQL
- HTML
- CSS
- JavaScript
- MySQL Connector
- SMTP Email Service

## Project Structure

```text
Flight_Booking_System/
│
├── static/
├── templates/
├── app.py
├── main.py
├── connection.py
├── flights.py
├── passenger.py
├── bookings.py
├── booking_history.py
├── cancel_booking.py
├── email_service.py
├── otp_service.py
├── web_booking.py
├── web_booking_history.py
├── web_cancel_booking.py
├── web_login.py
├── web_passenger.py
├── requirements.txt
├── .gitignore
└── README.md
```

## Installation and Setup

### 1. Clone the repository

```bash
git https://github.com/Anshubhan06/Flight_Booking_System.git
cd Flight_Booking_System
```

### 2. Create a virtual environment

```bash
python -m venv venv
```

Activate it on Windows:

```bash
venv\Scripts\activate
```

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

### 4. Configure environment variables

Create a `.env` file in the project root directory.

Add the following variables:

```env
DB_HOST=localhost
DB_USER=your_mysql_username
DB_PASSWORD=your_mysql_password
DB_NAME=flight_booking_system

SECRET_KEY=your_secret_key

EMAIL_ADDRESS=your_email
EMAIL_PASSWORD=your_gmail_app_password
```

Use your own credentials. Never upload `.env` to GitHub.

### 5. Configure MySQL

- Install and start MySQL Server.
- Create the database named `flight_booking_system`.
- Set up the required tables using the project's database schema.
- Add flight records for testing.

### 6. Run the application

```bash
python app.py
```

Open the local URL displayed in your terminal.

## Important Notes

- This is an educational demonstration project.
- Email OTP verification uses SMTP.
- Payment gateway integration is not implemented.
- Use test passenger information while experimenting.

## Future Improvements

- Payment gateway integration
- Improved responsive user interface
- Flight filtering and sorting
- Deployment and production configuration

## Author

**Anshubhan Singh**

B.Tech – Computer Science and Engineering

GitHub: https://github.com/Anshubhan06
