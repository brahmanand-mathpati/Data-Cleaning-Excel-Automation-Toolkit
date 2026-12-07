"""Generate a synthetic messy retail sales CSV for demos/tests.

Mirrors the kind of mess a real client file has: mixed date formats, broken
phone numbers, currency symbols, inconsistent text case, blanks, and exact
duplicate rows. Purely synthetic data, no real customer records.
"""

import random

import pandas as pd

random.seed(42)

FIRST_NAMES = ["amit", "PRIYA", "Rohan", "sneha", "VIKRAM", "Anita", "Karan", "meera"]
LAST_NAMES = ["Sharma", "verma", "GUPTA", "Singh", "iyer", "Rao", "KAPOOR", "Nair"]
CITIES = ["mumbai", "Delhi", "BANGALORE", "pune ", " Chennai", "kolkata", None, "Hyderabad"]
PRODUCTS = ["laptop stand", "USB CABLE", "Wireless Mouse", "keyboard", "monitor stand", "webcam"]

DATE_FORMATS = ["%Y-%m-%d", "%m/%d/%Y", "%d-%m-%Y", "%d.%m.%Y", "%B %d, %Y"]
PHONE_STYLES = [
    lambda d: d,
    lambda d: f"{d[:3]}-{d[3:6]}-{d[6:]}",
    lambda d: f"({d[:3]}) {d[3:6]}-{d[6:]}",
    lambda d: f"+91 {d}",
    lambda d: f"{d[:5]} {d[5:]}",
]
PRICE_STYLES = [
    lambda n: f"${n:,.2f}",
    lambda n: f"{n:.2f}",
    lambda n: f"USD {n:.2f}",
    lambda n: f"Rs. {n:,.2f}",
]


def random_date():
    start = pd.Timestamp("2024-01-01")
    end = pd.Timestamp("2024-12-31")
    ts = start + (end - start) * random.random()
    fmt = random.choice(DATE_FORMATS)
    return ts.strftime(fmt)


def random_phone():
    digits = "".join(str(random.randint(0, 9)) for _ in range(10))
    style = random.choice(PHONE_STYLES)
    return style(digits)


def random_price(low=199, high=4999):
    amount = round(random.uniform(low, high), 2)
    style = random.choice(PRICE_STYLES)
    return style(amount)


def build_rows(n=180):
    rows = []
    for i in range(1, n + 1):
        qty = random.randint(1, 5)
        unit_price_raw = random_price()
        name = f"{random.choice(FIRST_NAMES)} {random.choice(LAST_NAMES)}"
        rows.append(
            {
                "order_id": f"ORD{1000 + i}",
                "customer_name": name,
                "phone": random_phone() if random.random() > 0.05 else "12345",
                "email": f"{name.split()[0].lower()}{i}@example.com".upper() if random.random() > 0.5 else f"{name.split()[0].lower()}{i}@example.com",
                "order_date": random_date(),
                "product": random.choice(PRODUCTS),
                "quantity": qty,
                "unit_price": unit_price_raw,
                "total": random_price(qty * 150, qty * 5000),
                "city": random.choice(CITIES),
            }
        )
    return rows


def inject_messiness(rows):
    # Blank out a few required fields to create "unfixable" rows.
    for idx in random.sample(range(len(rows)), 6):
        field = random.choice(["customer_name", "order_date", "order_id"])
        rows[idx][field] = ""

    # Garbage phone numbers that can't be fixed.
    for idx in random.sample(range(len(rows)), 4):
        rows[idx]["phone"] = "N/A"

    # Garbage date values.
    for idx in random.sample(range(len(rows)), 3):
        rows[idx]["order_date"] = "unknown"

    # Exact duplicate rows (copy an existing row verbatim).
    duplicates = [dict(rows[i]) for i in random.sample(range(len(rows)), 10)]
    rows.extend(duplicates)

    random.shuffle(rows)
    return rows


def main():
    rows = build_rows(180)
    rows = inject_messiness(rows)
    df = pd.DataFrame(rows)
    out_path = "data/sample_messy_sales.csv"
    df.to_csv(out_path, index=False)
    print(f"Wrote {len(df)} rows to {out_path}")


if __name__ == "__main__":
    main()
