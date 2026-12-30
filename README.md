# LuxeStay: Hotel Management System

A desktop hotel booking application built with Python, Tkinter and MySQL, created as a Class 12 Computer Science project.

## Features

**Guest Portal**
- View which suites are available or reserved
- Book a suite with guest and stay details
- Booked suites cannot be booked again

**Manager Dashboard**
- Add new suites
- Search bookings by guest, suite, booking ID or phone
- Sort by name, check-in date or booking ID
- Edit or cancel bookings
- Track total suites, occupancy and estimated revenue

## Tech Stack

- Python 3
- Tkinter (interface)
- MySQL with `mysql-connector-python` (database)

## Getting Started

### Prerequisites
- Python 3 with Tkinter
- A running MySQL server

### Installation

```bash
git clone https://github.com/lakshanmanoj24-cmyk/LuxeStay.git
cd LuxeStay
pip install mysql-connector-python
```

### Configuration

The app connects to MySQL on `localhost` with user `root` and password `root`. If yours differ, edit `DB_CONFIG` at the top of the script.

### Run

```bash
python "Luxe(but in yellow) copy.py"
```

On first run, the app creates the `luxestay_db` database, its tables and five sample suites.

## Database

|     Table     |                                Columns                                            |
|---------------|-----------------------------------------------------------------------------------|
| `rooms`       | `room_id`, `name`, `type`, `price`, `status`                                      |   
| `bookings`    | `booking_id`, `room_name`, `guest_name`, `phone`, `checkin`, `checkout`, `guests` |

`bookings.room_name` is a foreign key to `rooms.name`.

## Limitations

- The manager dashboard has no login.
- Availability is a single status per suite, not checked by date.
- Estimated revenue uses a flat rate of ₹12,500 per booked suite.
- Dates and phone numbers have no format check in the app.

## Author

M Lakshan Acharya
