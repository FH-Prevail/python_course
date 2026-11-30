# -*- coding: utf-8 -*-
"""build_evidence.py - every number the slides, the notebooks and the READMEs quote.

    python3 data/make_dataset.py          # only if the data changes
    python3 analysis/build_evidence.py    # writes evidence/results.json

Nothing on a slide or in a # CHECK line is typed in: it is read from evidence/results.json. The
notebooks compute the same numbers with their own cells, and scripts/verify_notebooks.py compares
what they print with the CHECK lines, so two implementations have to agree.

The script stops if a finding the session teaches no longer holds (for example: dropping the
returns must change the best-selling product).

Our four rules for the shop data (the notebooks call them "our rules"):
  1. Remove repeated rows first.
  2. A return is a row with a negative Quantity. Returns stay in: units and revenue count after returns.
  3. An order is an invoice whose number does not start with "C".
  4. Rows without CustomerID stay in; leave them out only for questions about customers.
  Revenue of a row = Quantity x UnitPrice.
"""
import json
from pathlib import Path

import numpy as np
import pandas as pd
from sklearn.cluster import KMeans
from sklearn.metrics import adjusted_rand_score
from sklearn.preprocessing import StandardScaler

ROOT = Path(__file__).resolve().parents[1]
MONTHS = ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"]
MONTHS_LONG = ["January", "February", "March", "April", "May", "June", "July", "August", "September", "October",
               "November", "December"]
SEGMENT_ORDER = ["Occasional buyers", "Regulars", "Gift buyers", "Business customers"]


def stop(condition, message):
    if not condition:
        raise SystemExit("EVIDENCE STOPPED: " + message)


def r2(x):
    return round(float(x), 2)


def clean(raw):
    """Our rules 1 and 2: repeated rows out, dates as dates, revenue per row. Returns and guests stay in."""
    data = raw.drop_duplicates().copy()
    data["InvoiceDate"] = pd.to_datetime(data["InvoiceDate"])
    data["Month"] = data["InvoiceDate"].dt.month
    data["Revenue"] = data["Quantity"] * data["UnitPrice"]
    return data


def best_product(table):
    units = table.groupby("Description")["Quantity"].sum().sort_values(ascending=False)
    return {"product": units.index[0], "units": int(units.iloc[0])}


def best_month(table):
    rev = (table["Quantity"] * table["UnitPrice"]).groupby(pd.to_datetime(table["InvoiceDate"]).dt.month).sum()
    return {"month": MONTHS_LONG[int(rev.idxmax()) - 1], "revenue": r2(rev.max())}


def customer_table(data):
    """One row per customer with an account: number of orders and revenue per order (after returns)."""
    known = data[data["CustomerID"].notna()]
    orders = known[~known["InvoiceNo"].str.startswith("C")].groupby("CustomerID")["InvoiceNo"].nunique()
    revenue = known.groupby("CustomerID")["Revenue"].sum()
    customers = pd.DataFrame({"orders": orders, "revenue": revenue}).dropna()
    customers["value_per_order"] = customers["revenue"] / customers["orders"]
    customers.index = customers.index.astype(int)
    return customers


def name_segments(customers, labels):
    """Give each k-means group a readable name from its centre: few or many orders, small or large orders."""
    centres = customers.assign(label=labels).groupby("label")[["orders", "value_per_order"]].mean()
    many = centres["orders"] > centres["orders"].mean()
    large = centres["value_per_order"] > centres["value_per_order"].mean()
    names = {}
    for label in centres.index:
        names[label] = {(False, False): "Occasional buyers", (True, False): "Regulars", (False, True): "Gift buyers",
                        (True, True): "Business customers"}[(bool(many[label]), bool(large[label]))]
    return pd.Series(labels, index=customers.index).map(names)


def main():
    raw = pd.read_csv(ROOT / "data" / "orders_2025.csv")
    data = clean(raw)
    is_return_invoice = data["InvoiceNo"].str.startswith("C")
    orders = data[~is_return_invoice]
    R = {}

    # ------------------------------------------------------------------ the export and its three surprises
    repeated = raw[raw.duplicated()]
    guests = data[data["CustomerID"].isna()]
    R["data"] = {
        "rows_raw": int(len(raw)), "columns": int(raw.shape[1]), "column_names": list(raw.columns),
        "first_day": str(data["InvoiceDate"].min().date()), "last_day": str(data["InvoiceDate"].max().date()),
        "repeated_rows": int(len(repeated)),
        "repeated_days": sorted(pd.to_datetime(repeated["InvoiceDate"]).dt.strftime("%Y-%m-%d").unique().tolist()),
        "rows": int(len(data)),
        "return_rows": int((data["Quantity"] < 0).sum()),
        "return_invoices": int(data.loc[is_return_invoice, "InvoiceNo"].nunique()),
        "no_customer_rows": int(len(guests)),
        "no_customer_rows_share": round(100 * len(guests) / len(data), 1),
        "invoices": int(data["InvoiceNo"].nunique()),
        "orders": int(orders["InvoiceNo"].nunique()),
        "guest_orders": int(orders.loc[orders["CustomerID"].isna(), "InvoiceNo"].nunique()),
        "customers": int(data["CustomerID"].nunique()),
        "products": int(data["Description"].nunique()),
        "countries": int(data["Country"].nunique()),
        "quantity_min": int(data["Quantity"].min()), "quantity_max": int(data["Quantity"].max()),
        "return_rows_raw": int((raw["Quantity"] < 0).sum()), "no_customer_rows_raw": int(raw["CustomerID"].isna().sum()),
        "austria_rows_raw": int((raw["Country"] == "Austria").sum()),
        "rows_50_units_raw": int((raw["Quantity"] >= 50).sum()),
    }
    R["data"]["guest_orders_share"] = round(100 * R["data"]["guest_orders"] / R["data"]["orders"], 1)
    # five rows for the slide "A DataFrame In One Picture": the first Austrian order with three lines, and two returns
    first = next(g for _, g in orders[orders["Country"] == "Austria"].groupby("InvoiceNo", sort=False) if len(g) == 3)
    some_returns = data[(data["Quantity"] < 0) & (data["Quantity"] > -10)].head(2)
    R["data"]["sample_rows"] = [
        {"InvoiceNo": r["InvoiceNo"], "Description": r["Description"], "Quantity": int(r["Quantity"]),
         "InvoiceDate": r["InvoiceDate"].strftime("%Y-%m-%d %H:%M"), "UnitPrice": f"{r['UnitPrice']:.2f}",
         "CustomerID": "" if pd.isna(r["CustomerID"]) else str(int(r["CustomerID"])), "Country": r["Country"]}
        for _, r in pd.concat([first, some_returns]).iterrows()]
    stop((data.loc[data["Quantity"] < 0, "InvoiceNo"].str.startswith("C")).all()
         and (data.loc[is_return_invoice, "Quantity"] < 0).all(), "returns and C invoices must be the same rows")
    stop(len(R["data"]["repeated_days"]) == 2, "the repeated rows must come from two days")

    # ------------------------------------------------------------------ revenue under four cleaning choices
    net = data["Revenue"].sum()
    R["revenue"] = {
        "net": r2(net), "net_eur": int(round(net)),
        "raw_sum": r2((raw["Quantity"] * raw["UnitPrice"]).sum()),
        "returns_dropped": r2(data.loc[data["Quantity"] > 0, "Revenue"].sum()),
        "no_guests": r2(data.loc[data["CustomerID"].notna(), "Revenue"].sum()),
        "returned_value": r2(-data.loc[data["Quantity"] < 0, "Revenue"].sum()),
        "guest_revenue": r2(guests["Revenue"].sum()),
        "guest_revenue_share": round(100 * guests["Revenue"].sum() / net, 1),
        "repeated_value": r2((repeated["Quantity"] * repeated["UnitPrice"]).sum()),
    }
    choices = [
        ("Nothing cleaned: sum everything", raw),
        ("Repeats removed, then returns deleted", data[data["Quantity"] > 0]),
        ("Repeats removed, then guests deleted", data[data["CustomerID"].notna()]),
        ("Our rules", data),
    ]
    R["choices"] = []
    for label, table in choices:
        bp, bm = best_product(table), best_month(table)
        rev = float((table["Quantity"] * table["UnitPrice"]).sum())
        R["choices"].append({"choice": label, "revenue": r2(rev), "revenue_eur": int(round(rev)),
                             "best_product": bp["product"], "best_units": bp["units"], "best_month": bm["month"]})
    stop(R["choices"][1]["best_product"] != R["choices"][3]["best_product"],
         "deleting the returns must change the best-selling product")
    stop(R["choices"][1]["best_month"] != R["choices"][3]["best_month"], "deleting the returns must change the best month")
    stop(len({c["revenue"] for c in R["choices"]}) == 4, "the four cleaning choices must give four revenue totals")

    # ------------------------------------------------------------------ the one large cancelled order
    big = data.loc[data["Quantity"].idxmax()]
    back = data[(data["Quantity"] == -big["Quantity"]) & (data["StockCode"] == big["StockCode"])].iloc[0]
    R["cancelled"] = {"invoice": big["InvoiceNo"], "return_invoice": back["InvoiceNo"], "product": big["Description"],
                      "quantity": int(big["Quantity"]), "day": str(big["InvoiceDate"].date()),
                      "back_day": str(back["InvoiceDate"].date()), "value": r2(big["Revenue"]),
                      "value_eur": int(round(big["Revenue"])), "country": big["Country"],
                      "has_customer": bool(pd.notna(big["CustomerID"]))}
    stop(not R["cancelled"]["has_customer"], "the cancelled order must be a guest order")

    # ------------------------------------------------------------------ products
    units = data.groupby("Description")["Quantity"].sum().sort_values(ascending=False)
    revenue_by_product = data.groupby("Description")["Revenue"].sum().sort_values(ascending=False)
    sold = data[data["Quantity"] > 0].groupby("Description")["Quantity"].sum()
    returned = -data[data["Quantity"] < 0].groupby("Description")["Quantity"].sum()
    rate = (100 * returned / sold).dropna().sort_values(ascending=False)
    return_lines = data[data["Quantity"] < 0].groupby("Description").size().sort_values(ascending=False)
    R["products"] = {
        "top10": [{"product": p, "units": int(u)} for p, u in units.head(10).items()],
        "best": {"product": units.index[0], "units": int(units.iloc[0])},
        "second": {"product": units.index[1], "units": int(units.iloc[1])},
        "best_by_revenue": {"product": revenue_by_product.index[0], "revenue": r2(revenue_by_product.iloc[0]),
                            "revenue_eur": int(round(revenue_by_product.iloc[0]))},
        "return_rate_top": [{"product": p, "rate": round(float(v), 1), "sold": int(sold[p]), "returned": int(returned[p])}
                            for p, v in rate.head(3).items()],
        "most_return_lines": {"product": return_lines.index[0], "lines": int(return_lines.iloc[0])},
        "teapot": {"product": "Glass Teapot 1 l", "sold": int(sold["Glass Teapot 1 l"]),
                   "returned": int(returned["Glass Teapot 1 l"]), "rate": round(float(rate["Glass Teapot 1 l"]), 1),
                   "return_lines": int(return_lines["Glass Teapot 1 l"])},
    }
    stop(R["products"]["best"]["product"] != R["products"]["best_by_revenue"]["product"],
         "best by units and best by revenue should be different products")
    stop(R["products"]["most_return_lines"]["product"] == "Glass Teapot 1 l", "the teapot must have the most return rows")

    # ------------------------------------------------------------------ months
    by_month = data.groupby("Month")["Revenue"].sum()
    orders_by_month = orders.groupby("Month")["InvoiceNo"].nunique()
    R["months"] = {
        "names": MONTHS, "revenue": [r2(v) for v in by_month], "revenue_k": [round(float(v) / 1000, 1) for v in by_month],
        "orders": [int(v) for v in orders_by_month],
        "best": {"month": MONTHS_LONG[int(by_month.idxmax()) - 1], "number": int(by_month.idxmax()),
                 "revenue": r2(by_month.max()), "revenue_eur": int(round(by_month.max()))},
        "worst": {"month": MONTHS_LONG[int(by_month.idxmin()) - 1], "number": int(by_month.idxmin()),
                  "revenue": r2(by_month.min()), "revenue_eur": int(round(by_month.min()))},
    }
    stop(R["months"]["best"]["month"] == "December", "December must be the best month under our rules")

    # ------------------------------------------------------------------ countries
    c = pd.DataFrame({"orders": orders.groupby("Country")["InvoiceNo"].nunique(),
                      "revenue": data.groupby("Country")["Revenue"].sum()})
    c["per_order"] = c["revenue"] / c["orders"]
    c = c.sort_values("orders", ascending=False)
    R["countries"] = {
        "table": [{"country": k, "orders": int(v["orders"]), "revenue": r2(v["revenue"]),
                   "revenue_eur": int(round(v["revenue"])), "per_order": r2(v["per_order"])} for k, v in c.iterrows()],
        "most_orders": {"country": c.index[0], "orders": int(c["orders"].iloc[0])},
        "highest_per_order": {"country": c["per_order"].idxmax(), "per_order": r2(c["per_order"].max())},
    }
    stop(R["countries"]["most_orders"]["country"] != R["countries"]["highest_per_order"]["country"],
         "most orders and highest value per order should be different countries")

    # ------------------------------------------------------------------ the AI-written cell with one wrong line
    wrong = data.groupby("Country")["Revenue"].mean()
    R["bug"] = {
        "wrong": {k: r2(v) for k, v in wrong.sort_values(ascending=False).items()},
        "right": {k: r2(v) for k, v in c["per_order"].sort_values(ascending=False).items()},
        "country": R["countries"]["highest_per_order"]["country"],
        "wrong_top": r2(wrong[R["countries"]["highest_per_order"]["country"]]),
        "right_top": R["countries"]["highest_per_order"]["per_order"],
        # the tiny test of notebook 3 and the slide: order 1 has three lines, order 2 has one
        "tiny": {"invoices": ["1", "1", "1", "2"], "lines": [10, 20, 30, 40], "order_values": [60, 40],
                 "mean_order_value": 50.0, "mean_of_lines": 25.0},
    }
    stop(R["bug"]["wrong_top"] < 0.6 * R["bug"]["right_top"], "the wrong line must be clearly off")

    # ------------------------------------------------------------------ customers and k-means
    customers = customer_table(data)
    X = customers[["orders", "value_per_order"]]
    scaled = KMeans(n_clusters=4, n_init=10, random_state=0).fit_predict(StandardScaler().fit_transform(X))
    unscaled = KMeans(n_clusters=4, n_init=10, random_state=0).fit_predict(X)
    for seed in range(1, 6):   # the scaled result must not depend on the random start
        again = KMeans(n_clusters=4, n_init=1, random_state=seed).fit_predict(StandardScaler().fit_transform(X))
        stop(adjusted_rand_score(scaled, again) == 1.0, f"scaled k-means changes with the random start (seed {seed})")
    segment = name_segments(customers, scaled)
    stop(sorted(segment.unique()) == sorted(SEGMENT_ORDER), "k-means on scaled data must find four nameable groups")
    truth_file = ROOT / "data" / "_customer_kinds.csv"
    if truth_file.exists():
        truth = pd.read_csv(truth_file).set_index("CustomerID")["kind"].reindex(customers.index)
        stop(adjusted_rand_score(truth, scaled) >= 0.97, "scaled k-means must find the four planted customer kinds")
    total = float(net)
    seg_rows = []
    for name in SEGMENT_ORDER:
        part = customers[segment == name]
        seg_rows.append({"segment": name, "customers": int(len(part)),
                         "customers_share": round(100 * len(part) / len(customers), 1),
                         "orders_mean": round(float(part["orders"].mean()), 1),
                         "value_mean": round(float(part["value_per_order"].mean()), 1),
                         "revenue": r2(part["revenue"].sum()), "revenue_eur": int(round(part["revenue"].sum())),
                         "revenue_share": round(100 * part["revenue"].sum() / total, 1)})
    # without scaling the groups are only bands of order value: regulars share a group with one-time buyers
    stop(adjusted_rand_score(scaled, unscaled) < 0.5, "without scaling, k-means should give clearly different groups")
    bands = customers.assign(group=unscaled, segment=segment)
    band_rows = []
    for g, part in sorted(bands.groupby("group"), key=lambda kv: kv[1]["value_per_order"].mean()):
        mix = part["segment"].value_counts()
        band_rows.append({"customers": int(len(part)), "value_from": int(part["value_per_order"].min()),
                          "value_to": int(round(part["value_per_order"].max())),
                          "orders_from": int(part["orders"].min()), "orders_to": int(part["orders"].max()),
                          "mix": ", ".join(f"{int(n)} {name.lower()}" for name, n in mix.items())})
    for seed in range(6):
        other = KMeans(n_clusters=4, n_init=10 if seed == 0 else 1, random_state=seed).fit_predict(X)
        share = pd.crosstab(other, segment, normalize="index")
        own = share.index[(share.get("Regulars", 0) > 0.9)]
        stop(len(own) == 0, f"without scaling, the regulars must never get a group of their own (seed {seed})")
        stop(adjusted_rand_score(scaled, other) < 0.6, f"without scaling the groups must differ clearly (seed {seed})")
    # three real customers for the tiny example: the one closest to the centre of three groups
    def typical(name):
        part = customers[segment == name]
        z = (part[["orders", "value_per_order"]] - part[["orders", "value_per_order"]].mean()) / part[["orders", "value_per_order"]].std()
        row = part.loc[(z ** 2).sum(axis=1).idxmin()]
        return {"customer": int(row.name), "orders": int(row["orders"]), "value_per_order": round(float(row["value_per_order"]), 0)}
    a, b, cc = typical("Gift buyers"), typical("Business customers"), typical("Occasional buyers")
    sd_o, sd_v = float(X["orders"].std(ddof=0)), float(X["value_per_order"].std(ddof=0))
    dist = lambda p, q, so=1.0, sv=1.0: float(np.hypot((p["orders"] - q["orders"]) / so,
                                                      (p["value_per_order"] - q["value_per_order"]) / sv))
    R["customers"] = {
        "n": int(len(customers)),
        "orders_min": int(customers["orders"].min()), "orders_max": int(customers["orders"].max()),
        "value_min": round(float(customers["value_per_order"].min()), 1),
        "value_max": round(float(customers["value_per_order"].max()), 1),
        "value_min_eur": int(round(customers["value_per_order"].min())),
        "value_max_eur": int(round(customers["value_per_order"].max())),
        "segments": seg_rows,
        "sizes_scaled": sorted([s["customers"] for s in seg_rows], reverse=True),
        "unscaled_bands": band_rows,
        "agreement_unscaled": round(float(adjusted_rand_score(scaled, unscaled)), 2),
        "guest_revenue_share": R["revenue"]["guest_revenue_share"],
        "scale_demo": {"gift": a, "business": b, "occasional": cc,
                       "sd_orders": round(sd_o, 1), "sd_value": round(sd_v, 1),
                       "raw_gift_business": round(dist(a, b), 1), "raw_gift_occasional": round(dist(a, cc), 1),
                       "scaled_gift_business": round(dist(a, b, sd_o, sd_v), 2),
                       "scaled_gift_occasional": round(dist(a, cc, sd_o, sd_v), 2)},
    }
    business = seg_rows[3]
    stop(business["customers_share"] < 6 and business["revenue_share"] > 50,
         "the business customers should be few and bring more than half of the revenue")
    out = ROOT / "evidence" / "results.json"
    out.parent.mkdir(exist_ok=True)
    out.write_text(json.dumps(R, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    # the customer table with its segment, for the figures of the deck (lecturer side) and for checks
    customers.assign(segment=segment, unscaled=unscaled).to_csv(ROOT / "evidence" / "customers_segments.csv")
    print(f"evidence/results.json written: {R['data']['rows_raw']:,} rows in the export, "
          f"{R['data']['rows']:,} after repeats, revenue {R['revenue']['net']:,.2f} euro, "
          f"best product {R['products']['best']['product']} ({R['products']['best']['units']:,} units)")


if __name__ == "__main__":
    main()
