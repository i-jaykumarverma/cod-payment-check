# COD payment check

![tests](https://github.com/i-jaykumarverma/cod-payment-check/actions/workflows/tests.yml/badge.svg)

A small Python tool that matches cash on delivery payments from a courier with delivered orders.

| Status | Meaning |
|---|---|
| PAID | Full amount received |
| SHORT PAID | Less than the order amount |
| OVERDUE | Nothing received and the due date has passed |
| NOT DUE YET | Nothing received, still within the due days |
| PAID EXTRA | More than the order amount, often a double entry |
| NOT IN ORDERS | Payment for an order that is not in the list |

The CSV files are made up. They do not come from any real business or courier.

## Run it

Python 3.9 or newer. No extra packages are needed.

```
python check_payments.py --today 2026-01-15
```

Output on the sample data:

```
C-701   PAID           expected   499  received   499
C-702   SHORT PAID     expected   850  received   800
C-703   OVERDUE        expected  1200  received     0
C-704   NOT DUE YET    expected   640  received     0
C-705   PAID EXTRA     expected   300  received   600
C-799   NOT IN ORDERS  expected     0  received   450

Amount to follow up: 1250
Saved to payment_check.csv
```

## Use your own data

```
python check_payments.py --delivered my_orders.csv --payments my_payments.csv --due-days 7
```

Keep the same column names as the sample files. Dates are in YYYY-MM-DD format.

## Tests

```
python -m unittest
```

## Limits

The tool does not handle courier charges deducted from a payment. Those orders show as SHORT PAID.
