"""Match COD payments received from a courier with delivered orders.

Usage: python check_payments.py [--today 2026-01-15] [--due-days 7]
"""
import argparse
import csv
from collections import defaultdict
from datetime import date, timedelta
from decimal import Decimal
from pathlib import Path

HERE = Path(__file__).parent
FIELDS = ["order_id", "status", "expected", "received", "difference"]


def read_csv(path):
    with open(path, newline="", encoding="utf-8-sig") as f:
        return list(csv.DictReader(f))


def check(delivered, payments, today, due_days=7):
    received = defaultdict(Decimal)
    for p in payments:
        received[p["order_id"]] += Decimal(p["amount"])
    rows, known = [], set()
    for order in delivered:
        oid = order["order_id"]
        known.add(oid)
        expected, got = Decimal(order["cod_amount"]), received.get(oid, Decimal(0))
        due = date.fromisoformat(order["delivered_on"]) + timedelta(days=due_days)
        if got == expected:
            status = "PAID"
        elif got > expected:
            status = "PAID EXTRA"
        elif got > 0:
            status = "SHORT PAID"
        else:
            status = "OVERDUE" if today > due else "NOT DUE YET"
        rows.append((oid, status, expected, got))
    rows += [(oid, "NOT IN ORDERS", Decimal(0), got) for oid, got in received.items() if oid not in known]
    return [dict(zip(FIELDS, (*r, r[3] - r[2]))) for r in rows]


def main():
    p = argparse.ArgumentParser(description="Match COD payments with delivered orders.")
    p.add_argument("--delivered", default=HERE / "delivered.csv")
    p.add_argument("--payments", default=HERE / "payments.csv")
    p.add_argument("--today", type=date.fromisoformat, default=date.today())
    p.add_argument("--due-days", type=int, default=7)
    p.add_argument("--out", default="payment_check.csv")
    a = p.parse_args()
    rows = check(read_csv(a.delivered), read_csv(a.payments), a.today, a.due_days)
    with open(a.out, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=FIELDS)
        w.writeheader()
        w.writerows(rows)
    for r in rows:
        print(f"{r['order_id']:<7} {r['status']:<14} expected {r['expected']:>5}  received {r['received']:>5}")
    pending = sum(-r["difference"] for r in rows if r["status"] in ("OVERDUE", "SHORT PAID"))
    print(f"\nAmount to follow up: {pending}\nSaved to {a.out}")


if __name__ == "__main__":
    main()
