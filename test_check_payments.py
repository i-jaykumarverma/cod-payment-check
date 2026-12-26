import unittest
from datetime import date

from check_payments import HERE, check, read_csv


class CheckPayments(unittest.TestCase):
    def test_sample_data(self):
        rows = check(read_csv(HERE / "delivered.csv"), read_csv(HERE / "payments.csv"), date(2026, 1, 15))
        self.assertEqual({r["order_id"]: r["status"] for r in rows}, {
            "C-701": "PAID", "C-702": "SHORT PAID", "C-703": "OVERDUE",
            "C-704": "NOT DUE YET", "C-705": "PAID EXTRA", "C-799": "NOT IN ORDERS"})

    def test_due_date_is_not_overdue(self):
        order = [{"order_id": "1", "delivered_on": "2026-01-01", "cod_amount": "100"}]
        self.assertEqual(check(order, [], date(2026, 1, 8))[0]["status"], "NOT DUE YET")
        self.assertEqual(check(order, [], date(2026, 1, 9))[0]["status"], "OVERDUE")

    def test_two_part_payment(self):
        order = [{"order_id": "1", "delivered_on": "2026-01-01", "cod_amount": "100.50"}]
        paid = [{"order_id": "1", "amount": "60.25"}, {"order_id": "1", "amount": "40.25"}]
        self.assertEqual(check(order, paid, date(2026, 1, 2))[0]["status"], "PAID")


if __name__ == "__main__":
    unittest.main()
