# Cleaning rules sheet (sales files)

Agree these with the client **before** any work on their files. Changes after
sign-off are written down with extra time and price first.

| # | Column(s) | Rule | If it cannot be applied |
|---|---|---|---|
| 1 | All | Remove exact duplicate rows, keep the first | - |
| 2 | `order_date` | Convert to `YYYY-MM-DD`. `03/04/2024` = 4 March, `03-04-2024` = 3 April | Flag the row |
| 3 | `phone` | `+<country>-<10 digits>`, `+91` when no country code | Flag the row |
| 4 | `unit_price`, `total` | Remove currency symbols and commas, keep a number | Flag the row |
| 5 | `quantity` | Keep a number | Flag the row |
| 6 | `customer_name`, `city`, `product` | Trim spaces, Title Case | - |
| 7 | `email` | Trim spaces, lowercase | - |
| 8 | `order_id`, `customer_name`, `order_date`, `total` | Must not be blank | Flag the row |
| 9 | `city` | Fill a blank with `Unknown` | - |

## Stock and customer files

Rules 1, 2, 3 and 6 to 9 work the same way on these columns.

| Type | Dates | Amounts | Must not be blank | Filled with `Unknown` |
|---|---|---|---|---|
| Stock | `last_restocked` | `unit_cost`, `quantity` | `sku`, `product`, `quantity` | `category`, `supplier` |
| Customers | `signup_date` | - | `customer_id`, `customer_name` | `city` |

Client name: ______________________

Approved by: ______________________  Date: ____________
