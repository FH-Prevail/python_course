# -*- coding: utf-8 -*-
"""make_dataset.py - the course data: every order line of an invented online shop in 2025.

    python3 data/make_dataset.py        # writes data/orders_2025.csv (fixed seed: always the same file)

The shop "Dachs Kaffee & Tee" (Dachs is German for badger) sells coffee, tea and the gear around
them. It is invented, and so are its customers. The export has the eight columns of the well-known
"Online Retail" data set (InvoiceNo, StockCode, Description, Quantity, InvoiceDate, UnitPrice,
CustomerID, Country), so everything you learn here carries over to that data.

Three things are hidden in the export on purpose; the notebooks find them:

1. Repeated rows:      every row of 17 and 18 March 2025 is in the file twice (an export glitch).
2. Returns:            a return is a row with a negative Quantity on an invoice that starts with "C".
                       One guest ordered 6,000 packs of Chocolate Beans on 12 November and cancelled
                       two days later; the Glass Teapot often arrives broken and comes back.
3. Guest orders:       about one invoice in eleven has no CustomerID (the buyer had no account).

Four kinds of customers are in the data (the export does not say who is which): occasional buyers,
regulars, gift buyers and business customers. Notebook 3 finds them again with k-means.
"""
from pathlib import Path

import numpy as np
import pandas as pd

SEED = 2026
YEAR = 2025
OUT = Path(__file__).resolve().parent / "orders_2025.csv"

# code, description, unit price in euro, kind
PRODUCTS = [
    ("C101", "Espresso Beans 1 kg", 24.90, "coffee"),
    ("C102", "Espresso Beans 250 g", 8.90, "coffee"),
    ("C103", "Filter Coffee 500 g", 12.90, "coffee"),
    ("C104", "Decaf Beans 250 g", 9.50, "coffee"),
    ("C105", "Organic Arabica 500 g", 15.90, "coffee"),
    ("C106", "Coffee Capsules 20 pcs", 7.90, "coffee"),
    ("C107", "Cold Brew Bottle 330 ml", 4.50, "coffee"),
    ("T201", "Green Tea 100 g", 6.90, "tea"),
    ("T202", "Earl Grey 100 g", 6.50, "tea"),
    ("T203", "Herbal Mix 100 g", 5.90, "tea"),
    ("T204", "Chai Spice 100 g", 7.20, "tea"),
    ("T205", "Peppermint 100 g", 5.50, "tea"),
    ("T206", "Rooibos 100 g", 5.90, "tea"),
    ("T207", "Matcha 30 g", 18.90, "tea"),
    ("T208", "Tea Sampler 6 x 20 g", 14.90, "tea"),
    ("G301", "Moka Pot", 29.90, "gear"),
    ("G302", "French Press", 34.90, "gear"),
    ("G303", "Hand Grinder", 49.90, "gear"),
    ("G304", "Milk Frother", 19.90, "gear"),
    ("G305", "Pour-Over Set", 39.90, "gear"),
    ("G306", "Paper Filters 100 pcs", 3.90, "gear"),
    ("G307", "Glass Teapot 1 l", 27.90, "gear"),
    ("G308", "Tea Infuser", 6.90, "gear"),
    ("G309", "Espresso Cups 2 pcs", 14.90, "gear"),
    ("G310", "Travel Mug", 22.90, "gear"),
    ("G311", "Digital Scale", 24.90, "gear"),
    ("G312", "Gooseneck Kettle", 59.90, "gear"),
    ("G313", "Espresso Machine Compact", 249.00, "gear"),
    ("S401", "Gift Box Classic", 39.90, "gift"),
    ("S402", "Gift Box Deluxe", 79.90, "gift"),
    ("S403", "Tea Advent Calendar", 29.90, "gift"),
    ("S404", "Chocolate Beans 150 g", 5.50, "sweet"),
    ("S405", "Biscotti 200 g", 4.90, "sweet"),
    ("S406", "Vanilla Syrup 250 ml", 6.90, "sweet"),
    ("S407", "Caramel Syrup 250 ml", 6.90, "sweet"),
    ("S408", "Sugar Sticks 100 pcs", 4.20, "sweet"),
]
CODE = {p[0]: p for p in PRODUCTS}

# How much each kind of customer likes each product (relative weights).
LIKES = {
    "occasional": dict(C102=9, C103=7, C104=3, C105=4, C106=10, C107=4, T201=6, T202=6, T203=6, T204=4, T205=5, T206=4,
                       T207=2, T208=4, G301=2, G302=2, G304=3, G306=6, G307=9, G308=4, G309=3, G310=4, G311=1,
                       S404=6, S405=5, S406=3, S407=3, S401=1, C101=3),
    "regular": dict(C101=10, C102=8, C103=9, C104=4, C105=7, C106=13, T201=6, T202=6, T203=5, T204=4, T205=4, T206=4,
                    T207=3, G306=7, S404=4, S405=4, S406=3, S407=3, G308=1, C107=3, G307=2),
    "gift": dict(S401=10, S402=8, G303=6, G305=6, G312=5, G313=3, G302=5, G301=4, G307=9, T208=5, T207=4, G309=5,
                 G310=4, G311=3, S404=3, S405=3, C105=3, G304=3),
    "business": dict(C101=14, C103=7, C106=11, G306=6, S408=8, S406=5, S407=5, S405=6, G309=3, T202=4, T203=4, T205=4,
                     C104=4, S404=4, C107=4),
}
# Month weights: when each kind of customer orders (January to December).
SEASON = {
    "occasional": [0.80, 0.75, 0.80, 0.80, 0.85, 0.80, 0.70, 0.70, 0.85, 1.00, 1.20, 1.75],
    "guest": [0.80, 0.75, 0.80, 0.80, 0.85, 0.80, 0.70, 0.70, 0.85, 1.00, 1.20, 1.75],
    "gift": [0.25, 0.30, 0.30, 0.35, 0.60, 0.30, 0.20, 0.20, 0.30, 0.50, 2.60, 6.10],
    "business": [1.00, 1.00, 1.05, 1.00, 1.00, 1.00, 0.85, 0.60, 1.05, 1.10, 1.10, 1.25],
}
# Products that sell in a season only (month -> factor on the weight).
PRODUCT_SEASON = {
    "S403": [0, 0, 0, 0, 0, 0, 0, 0, 0, 0.6, 5.0, 2.0],      # Tea Advent Calendar: October to December
    "C107": [0.2, 0.2, 0.5, 1.0, 1.8, 2.6, 3.0, 3.0, 1.6, 0.6, 0.2, 0.2],   # Cold Brew: summer
    "S401": [1, 1, 1, 1, 1.6, 1, 1, 1, 1, 1.2, 2.2, 3.0],
    "S402": [1, 1, 1, 1, 1.6, 1, 1, 1, 1, 1.2, 2.2, 3.0],
}
COUNTRIES = ["Austria", "Germany", "Switzerland", "Italy", "Czechia", "Hungary", "Slovenia"]
COUNTRY_P = {  # where each kind of customer lives
    "occasional": [0.64, 0.21, 0.02, 0.04, 0.04, 0.03, 0.02],
    "regular": [0.68, 0.20, 0.02, 0.03, 0.03, 0.02, 0.02],
    "gift": [0.44, 0.22, 0.20, 0.06, 0.03, 0.03, 0.02],
    "business": [0.50, 0.22, 0.18, 0.05, 0.02, 0.02, 0.01],
    "guest": [0.62, 0.22, 0.03, 0.05, 0.04, 0.02, 0.02],
}
N_CUSTOMERS = {"occasional": 620, "regular": 240, "gift": 110, "business": 42}
GUEST_INVOICES = 520
DUPLICATED_DAYS = ["2025-03-17", "2025-03-18"]
TEAPOT_RETURN_SHARE = 0.24          # share of Glass Teapot order lines that come back
OTHER_RETURN_SHARE = 0.022          # share of all other order lines that come back
BULK = dict(day="2025-11-12 09:41", back="2025-11-14 16:05", code="S404", quantity=6000, country="Germany")


def month_days(month):
    return pd.Period(f"{YEAR}-{month:02d}").days_in_month


def pick_time(rng, month=None, weights=None, weekdays_only=False):
    """One order moment in 2025: a month by its weight, a day, a time between 06:00 and 23:00."""
    while True:
        m = month or int(rng.choice(np.arange(1, 13), p=np.array(weights) / np.sum(weights)))
        d = int(rng.integers(1, month_days(m) + 1))
        ts = pd.Timestamp(YEAR, m, d)
        if weekdays_only and ts.dayofweek >= 5:
            continue
        hour = int(np.clip(rng.normal(14 if not weekdays_only else 10.5, 4 if not weekdays_only else 2), 6, 22))
        return ts + pd.Timedelta(hours=hour, minutes=int(rng.integers(0, 60)))


def basket(rng, kind, month, target):
    """Order lines (code, quantity) for one invoice: products the customer kind likes, value close to target."""
    likes = dict(LIKES["occasional" if kind == "guest" else kind])
    if kind in ("occasional", "guest", "gift") and month >= 10:
        likes["S403"] = 6
    codes = list(likes)
    w = np.array([likes[c] * PRODUCT_SEASON.get(c, [1] * 12)[month - 1] for c in codes], dtype=float)
    keep = w > 0
    codes, w = [c for c, k in zip(codes, keep) if k], w[keep]
    n_lines = {"occasional": rng.integers(1, 4), "guest": rng.integers(1, 4), "regular": rng.integers(2, 5),
               "gift": rng.integers(1, 4), "business": rng.integers(3, 7)}[kind]
    n_lines = int(min(n_lines, len(codes)))
    chosen = list(rng.choice(codes, size=n_lines, replace=False, p=w / w.sum()))
    qty = {c: 1 for c in chosen}
    value = lambda: sum(CODE[c][2] * q for c, q in qty.items())
    # a single expensive item may already be above the target: swap the dearest item for a cheaper one
    for _ in range(6):
        if value() <= target * 1.15 or len(chosen) == 0:
            break
        dearest = max(chosen, key=lambda c: CODE[c][2])
        cheaper = [c for c in codes if c not in qty and CODE[c][2] < CODE[dearest][2]]
        if not cheaper:
            break
        del qty[dearest]
        chosen.remove(dearest)
        new = str(rng.choice(cheaper))
        qty[new] = 1
        chosen.append(new)
    # then add units, one at a time, until the value is close to the target; a private buyer takes at most
    # three of an item of 15 euro or more and five of a cheaper one, and adds another product after that
    cap = lambda c: 60 if kind == "business" else (3 if CODE[c][2] >= 15 else 5)
    guard = 0
    while value() < target * 0.93 and guard < 400:
        guard += 1
        room = [c for c in chosen if qty[c] < cap(c) and value() + CODE[c][2] <= target * 1.07]
        if room:
            qty[str(rng.choice(room))] += 1
            continue
        more = [c for c in codes if c not in qty and value() + CODE[c][2] <= target * 1.07]
        if not more:
            break
        new = str(rng.choice(more))
        qty[new] = 1
        chosen.append(new)
    return sorted(qty.items())


def main():
    rng = np.random.default_rng(SEED)
    customers = []
    next_id = 12001
    for kind, n in N_CUSTOMERS.items():
        for _ in range(n):
            country = str(rng.choice(COUNTRIES, p=COUNTRY_P[kind]))
            if kind == "occasional":
                orders = int(np.clip(1 + rng.poisson(0.8), 1, 4))
                mean_value = rng.uniform(26, 60)
            elif kind == "regular":
                orders = int(np.clip(round(rng.normal(12, 2.2)), 8, 17))
                mean_value = rng.uniform(28, 62)
            elif kind == "gift":
                orders = int(np.clip(1 + rng.poisson(0.9), 1, 4))
                mean_value = rng.uniform(150, 260)
            else:
                orders = int(np.clip(round(rng.normal(27, 4.5)), 19, 40))
                mean_value = rng.uniform(190, 360)
            if country == "Switzerland":
                mean_value *= 1.12
            customers.append(dict(id=next_id, kind=kind, country=country, orders=orders, mean_value=mean_value))
            next_id += int(rng.integers(1, 6))

    invoices = []   # (time, customer id or None, country, kind, lines)
    for c in customers:
        kind = c["kind"]
        if kind == "regular":
            # about one order a month, with a start somewhere in the first weeks of the year
            months = sorted(rng.choice(np.arange(1, 13), size=min(c["orders"], 12), replace=False).tolist())
            months += rng.choice(np.arange(1, 13), size=c["orders"] - len(months)).tolist()
            times = [pick_time(rng, month=int(m)) for m in months]
        else:
            times = [pick_time(rng, weights=SEASON[kind], weekdays_only=(kind == "business")) for _ in range(c["orders"])]
        for t in sorted(times):
            target = c["mean_value"] * rng.uniform(0.82, 1.18)
            invoices.append((t, c["id"], c["country"], kind, basket(rng, kind, t.month, target)))
    for _ in range(GUEST_INVOICES):
        t = pick_time(rng, weights=SEASON["guest"])
        country = str(rng.choice(COUNTRIES, p=COUNTRY_P["guest"]))
        invoices.append((t, None, country, "guest", basket(rng, "guest", t.month, rng.uniform(24, 62))))

    # the one large order that was cancelled: a guest (no CustomerID), so it never shows in customer numbers
    invoices.append((pd.Timestamp(BULK["day"]), None, BULK["country"], "bulk", [(BULK["code"], BULK["quantity"])]))
    invoices.sort(key=lambda r: r[0])
    rows, returns = [], []
    number = 540001
    for t, cid, country, kind, lines in invoices:
        inv = str(number)
        number += int(rng.integers(1, 4))
        back = []
        for code, q in lines:
            rows.append((inv, code, CODE[code][1], q, t, CODE[code][2], cid, country))
            if kind == "bulk":
                continue
            share = TEAPOT_RETURN_SHARE if code == "G307" else OTHER_RETURN_SHARE
            if rng.random() < share:
                back.append((code, -int(rng.integers(1, q + 1))))
        if kind == "bulk":
            returns.append((pd.Timestamp(BULK["back"]), None, country, [(c_, -q_) for c_, q_ in lines]))
        elif back:
            when = t + pd.Timedelta(days=int(rng.integers(3, 15)), hours=int(rng.integers(-3, 4)))
            if when.year == YEAR:
                returns.append((when, cid, country, back))
    number = 570001
    for when, cid, country, back in sorted(returns, key=lambda r: r[0]):
        inv = f"C{number}"
        number += int(rng.integers(1, 4))
        for code, q in back:
            rows.append((inv, code, CODE[code][1], q, when, CODE[code][2], cid, country))

    df = pd.DataFrame(rows, columns=["InvoiceNo", "StockCode", "Description", "Quantity", "InvoiceDate", "UnitPrice",
                                     "CustomerID", "Country"])
    df = df.sort_values(["InvoiceDate", "InvoiceNo", "StockCode"], kind="stable").reset_index(drop=True)
    assert not df.duplicated().any(), "the clean data must not contain repeated rows"
    # the export glitch: two days are in the file twice, the second copy right after the first
    day = df["InvoiceDate"].dt.strftime("%Y-%m-%d")
    parts = []
    for d, block in df.groupby(day, sort=True):
        parts.append(block)
        if d in DUPLICATED_DAYS:
            parts.append(block)
    df = pd.concat(parts, ignore_index=True)
    df["InvoiceDate"] = df["InvoiceDate"].dt.strftime("%Y-%m-%d %H:%M")
    df["CustomerID"] = df["CustomerID"].astype("Int64")
    df.to_csv(OUT, index=False, lineterminator="\n")
    kinds = pd.DataFrame(customers)[["id", "kind"]].rename(columns={"id": "CustomerID"})
    kinds.to_csv(OUT.with_name("_customer_kinds.csv"), index=False, lineterminator="\n")   # lecturer only: the truth
    print(f"{OUT.name}: {len(df):,} rows, {df['InvoiceNo'].nunique():,} invoices, "
          f"{df['CustomerID'].nunique():,} customers, {OUT.stat().st_size / 1e6:.2f} MB")


if __name__ == "__main__":
    main()
