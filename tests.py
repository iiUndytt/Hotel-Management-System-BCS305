import unittest
from datetime import date, timedelta

from models import HotelError
from services import (RoomService, ReservationService, RoomFactory,
                      FlatRate, WeekendRate, LongStayDiscount)
from models import Suite, StandardRoom

TODAY = date.today()


def days(n):
    return TODAY + timedelta(days=n)


class HotelTests(unittest.TestCase):
    def setUp(self):
        self.rooms = RoomService()
        self.rooms.add_room("101", "Standard", 450)
        self.rooms.add_room("102", "Standard", 450)
        self.hotel = ReservationService(self.rooms)
        self.sara = self.hotel.add_guest("Sara")
        self.tariq = self.hotel.add_guest("Tariq")

    def test_double_booking_is_refused(self):
        self.hotel.reserve(self.sara.id, "101", days(0), days(3))
        with self.assertRaises(HotelError):
            self.hotel.reserve(self.tariq.id, "101", days(2), days(4))

    def test_back_to_back_stays_are_fine(self):
        self.hotel.reserve(self.sara.id, "101", days(0), days(2))
        self.hotel.reserve(self.tariq.id, "101", days(2), days(4))  # leaves the day Sara checks out

    def test_checkout_must_be_after_checkin(self):
        with self.assertRaises(HotelError):
            self.hotel.reserve(self.sara.id, "101", days(2), days(2))

    def test_available_rooms(self):
        self.hotel.reserve(self.sara.id, "101", days(0), days(2))
        free = [r.number for r in self.rooms.available_rooms(days(0), days(1))]
        self.assertEqual(free, ["102"])

    def test_cancel_frees_the_room(self):
        res = self.hotel.reserve(self.sara.id, "101", days(0), days(2))
        self.hotel.cancel(res.id)
        self.hotel.reserve(self.tariq.id, "101", days(0), days(2))  # works now

    def test_checkout_frees_the_room(self):
        res = self.hotel.reserve(self.sara.id, "101", days(0), days(2))
        self.hotel.check_in(res.id)
        self.hotel.check_out(res.id)
        self.assertEqual(len(self.rooms.available_rooms(days(0), days(2))), 2)

    def test_check_in_and_out_order(self):
        res = self.hotel.reserve(self.sara.id, "101", days(0), days(2))
        with self.assertRaises(HotelError):
            self.hotel.check_out(res.id)       # not checked in yet
        self.hotel.check_in(res.id)
        with self.assertRaises(HotelError):
            self.hotel.check_in(res.id)        # already checked in
        with self.assertRaises(HotelError):
            self.hotel.cancel(res.id)          # too late to cancel

    def test_total_price(self):
        res = self.hotel.reserve(self.sara.id, "101", days(0), days(3))
        self.assertEqual(res.total_price(), 1350)

    # ---- Factory ----
    def test_factory_builds_the_right_room(self):
        self.assertIsInstance(RoomFactory.create("301", "suite"), Suite)
        self.assertIsInstance(RoomFactory.create("105", "STANDARD"), StandardRoom)

    def test_factory_uses_default_price_unless_given(self):
        self.assertEqual(RoomFactory.create("301", "Suite").rate, 1200)
        self.assertEqual(RoomFactory.create("301", "Suite", 999).rate, 999)

    def test_factory_rejects_unknown_type(self):
        with self.assertRaises(HotelError):
            RoomFactory.create("999", "Penthouse")

    # ---- Strategy ----
    def test_pricing_plans(self):
        room = self.rooms.get_room("101")                  # 450 per night
        monday = date(2026, 11, 9)                          # a Monday
        week = monday + timedelta(days=7)
        self.assertEqual(FlatRate().total(room, monday, week), 3150)
        self.assertEqual(WeekendRate().total(room, monday, week), 3150 + 2 * 450 * 0.25)
        self.assertEqual(LongStayDiscount().total(room, monday, week), 3150 * 0.9)
        self.assertEqual(LongStayDiscount().total(room, monday, monday + timedelta(days=2)), 900)

    def test_reservation_keeps_the_plan_it_was_booked_with(self):
        res = self.hotel.reserve(self.sara.id, "101", days(0), days(2))
        self.hotel.pricing = LongStayDiscount()            # changed later
        self.assertIsInstance(res.pricing, FlatRate)

    # ---- Observer ----
    def test_listener_hears_events(self):
        heard = []
        self.hotel.add_listener(lambda event, res: heard.append(event))
        res = self.hotel.reserve(self.sara.id, "101", days(0), days(2))
        self.hotel.check_in(res.id)
        self.hotel.check_out(res.id)
        self.assertEqual(heard, ["reserved", "checked in", "checked out"])

    def test_broken_listener_does_not_stop_a_reservation(self):
        def broken(event, res):
            raise RuntimeError("oops")
        self.hotel.add_listener(broken)
        res = self.hotel.reserve(self.sara.id, "101", days(0), days(2))
        self.assertEqual(res.status, "Booked")


    # ---- guest self-service and identity ----
    def test_guest_registration_stores_a_salted_password_hash(self):
        guest = self.hotel.register_guest("New Guest", "new@example.com", "StaySafe88")
        self.assertIsNotNone(guest.password_salt)
        self.assertIsNotNone(guest.password_hash)
        self.assertNotEqual(guest.password_hash, "StaySafe88")
        self.assertEqual(len(guest.password_salt), 32)

    def test_guest_can_sign_in_with_case_insensitive_email(self):
        self.hotel.register_guest("New Guest", "new@example.com", "StaySafe88")
        guest = self.hotel.authenticate_guest("NEW@EXAMPLE.COM", "StaySafe88")
        self.assertEqual(guest.name, "New Guest")

    def test_guest_cannot_sign_in_with_wrong_password(self):
        self.hotel.register_guest("New Guest", "new@example.com", "StaySafe88")
        with self.assertRaises(HotelError):
            self.hotel.authenticate_guest("new@example.com", "WrongPass88")

    def test_guest_email_must_be_unique(self):
        self.hotel.register_guest("New Guest", "new@example.com", "StaySafe88")
        with self.assertRaises(HotelError):
            self.hotel.register_guest("Another Guest", "NEW@example.com", "Another88")

    def test_front_desk_guest_can_activate_matching_portal_account(self):
        front_desk_guest = self.hotel.add_guest("Nora Guest", "nora@example.com")
        portal_guest = self.hotel.register_guest(
            "Nora Guest", "NORA@example.com", "StaySafe88"
        )
        self.assertEqual(front_desk_guest.id, portal_guest.id)
        self.assertEqual(
            self.hotel.authenticate_guest("nora@example.com", "StaySafe88").id,
            front_desk_guest.id
        )

    def test_front_desk_guest_profile_cannot_be_claimed_with_another_name(self):
        self.hotel.add_guest("Nora Guest", "nora@example.com")
        with self.assertRaises(HotelError):
            self.hotel.register_guest("Different Name", "nora@example.com", "StaySafe88")

    def test_guest_password_must_be_at_least_eight_characters(self):
        with self.assertRaises(HotelError):
            self.hotel.register_guest("New Guest", "new@example.com", "short")

    def test_staff_must_confirm_guest_email_before_checkin(self):
        guest = self.hotel.register_guest("New Guest", "new@example.com", "StaySafe88")
        reservation = self.hotel.reserve(guest.id, "101", days(0), days(2))
        with self.assertRaises(HotelError):
            self.hotel.confirm_guest_identity(reservation.id, "wrong@example.com")
        confirmed = self.hotel.confirm_guest_identity(reservation.id, "NEW@example.com")
        self.assertEqual(confirmed.guest.id, guest.id)

    def test_guest_can_reserve_checkin_and_checkout_own_room(self):
        guest = self.hotel.register_guest("New Guest", "new@example.com", "StaySafe88")
        reservation = self.hotel.reserve(guest.id, "101", days(0), days(2))
        checked_in = self.hotel.guest_check_in(
            reservation.id, guest.id, "new@example.com"
        )
        self.assertEqual(checked_in.status, "Checked in")
        checked_out = self.hotel.guest_check_out(
            reservation.id, guest.id, "new@example.com"
        )
        self.assertEqual(checked_out.status, "Checked out")
        self.assertTrue(self.rooms.get_room("101").is_free(days(0), days(2)))

    def test_guest_cannot_manage_another_guests_reservation(self):
        guest_a = self.hotel.register_guest("Guest A", "a@example.com", "StaySafe88")
        guest_b = self.hotel.register_guest("Guest B", "b@example.com", "StaySafe88")
        reservation = self.hotel.reserve(guest_a.id, "101", days(0), days(2))
        with self.assertRaises(HotelError):
            self.hotel.guest_cancel(reservation.id, guest_b.id)
        with self.assertRaises(HotelError):
            self.hotel.guest_check_in(reservation.id, guest_b.id, "b@example.com")

    def test_guest_can_cancel_own_reservation_and_release_room(self):
        guest = self.hotel.register_guest("New Guest", "new@example.com", "StaySafe88")
        reservation = self.hotel.reserve(guest.id, "101", days(0), days(2))
        self.hotel.guest_cancel(reservation.id, guest.id)
        self.assertEqual(reservation.status, "Cancelled")
        self.assertTrue(self.rooms.get_room("101").is_free(days(0), days(2)))

    def test_reservation_cannot_start_in_the_past(self):
        guest = self.hotel.add_guest("Past Guest")
        with self.assertRaises(HotelError):
            self.hotel.reserve(guest.id, "101", date.today() - timedelta(days=1), days(1))

    def test_room_number_is_required(self):
        with self.assertRaises(HotelError):
            self.rooms.add_room("   ", "Standard")

    def test_room_rate_must_be_a_positive_finite_number(self):
        for rate in (0, -10, float("inf")):
            with self.assertRaises(HotelError):
                self.rooms.add_room(f"R{rate}", "Standard", rate)

    def test_available_room_search_rejects_past_or_invalid_dates(self):
        with self.assertRaises(HotelError):
            self.rooms.available_rooms(date.today() - timedelta(days=1), days(1))
        with self.assertRaises(HotelError):
            self.rooms.available_rooms(days(2), days(1))


if __name__ == "__main__":
    unittest.main()
