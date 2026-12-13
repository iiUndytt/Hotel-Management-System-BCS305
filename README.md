# Hotel Management System

This project is a Hotel Management system implemented for the Software Architecture class of BCS 305.

The system assists in the management of hotel rooms, guests and reservations. It enables employees to check booking, book a room, process guests' check-in/out and cancel reservations.

## Main Features

Add and view Hotel Rooms.
- Assist in Standard, Deluxe and Suite rooms.
- Reserve spaces according to the dates.
- Register guests.
- Make room reservations.
- Prevent double bookings.
- Calculate reservation prices.
- Confirm guests' identities at check in/out.
- Cancel reservations.
- Select pricing options.

## Project Structure

- `models.py` – This holds the primary classes like Room, Guest and Reservation.
- `services.py` – manages the rooms, make reservations, price and hotel operation.
This includes all the menus and demonstration code in 'main.py'.
- `tests.py` – Tests to check the system's functionality.

## Design Patterns

The project implements three design patterns in this way:

**1. Factory Pattern**

Standard, Deluxe and Suite are used to create room types to choose from.

**2. Strategy Pattern**

Used in making an estimation of the reservation prices. You can set flat, weekend (holiday) or long-stay discounts.

**3. Observer Pattern**

Communicated to inform other components of the system of certain reservation related events, such as guest checkout/cancelling a reservation.

## Code Structure

The prototype uses a simple layered structure:

- `gui.py` – Tkinter presentation layer with separate Guest, Front Desk and Manager workspaces.
- `main.py` – Optional console interface and scripted demonstration.
- `services.py` – Room, guest, reservation, identity-check and pricing rules.
- `models.py` – Room types, Guest and Reservation domain objects.
- `tests.py` – Automated tests for availability, pricing, booking, guest access and stay workflows.

The GUI and console both use the same services, so reservation rules are not duplicated.

## How to Run

Ensure Python 3.8 or later is installed.

Start the desktop application:

```bash
python gui.py
```

The desktop app has a different horizontal-navigation layout and a warm boutique-hotel theme. Guests can register/sign in, search rooms for dates, make reservations and manage their own stays. Front desk staff manage rooms, guest records and reservations. Managers can select the pricing strategy for new reservations.

The Guest Portal stores passwords as salted PBKDF2 hashes. A guest already entered by the front desk can activate portal access by matching the existing email and full name, then creating a password. Self-service actions are limited to the signed-in guest's own reservations; front-desk check-in/check-out requires matching the guest email.

This identity flow is suitable for a classroom prototype, not production authentication: it does not verify email ownership or provide password recovery. The prototype stores data in memory, so rooms, guest accounts and reservations reset when the program closes. It does not include a persistent database or production-grade staff login.

The console menu is also available:

```bash
python main.py
```

Run the demonstration:

```bash
python main.py demo
```

Run the tests:

```bash
python tests.py
```

## Notes

The system is configured with the sample rooms first to enable immediate testing of the features of the system.

The project will be a mini-working-prototype of hotel systems to show some concepts of operations and software architecture.
