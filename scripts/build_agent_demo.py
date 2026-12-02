"""The coding-agent part of the course: the prompts, the files, and the answers to expect.

    python3 scripts/build_agent_demo.py

In class the lecturer gives the shop data to a coding agent (GitHub Copilot) in four rounds: the quick question, the same
question with our rules, an interactive dashboard with Streamlit, and customer groups with k-means; an extra round, a
line an AI wrote that may be wrong, is for home. This file is the single source of those prompts. It writes
agent_demo/: README.md (how to repeat the rounds at home), average_order_value.py (the extra round) and customers.csv
(round 4). Every number in the README is computed here again from the data and must equal evidence/results.json, or the
script stops.
"""
import json
import sys
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
R = json.loads((ROOT / "evidence" / "results.json").read_text(encoding="utf-8"))
CSV = ROOT / "data" / "orders_2025.csv"
OUT = ROOT / "agent_demo"

COPILOT_URL = "https://github.com/features/copilot"     # the Copilot app
EDUCATION_URL = "https://education.github.com/pack"      # GitHub Education: Copilot Student for verified students

# Round 1, word for word the prompt of the recorded agent answers in evidence/ai_answers/quick_*.json.
QUICK = ("There is a CSV file orders_2025.csv in this folder: the 2025 export of an online shop for coffee and tea, "
         "one row per order line. What is the best-selling product, and in which month did we sell the most? "
         "You may run Python with pandas to look at the file. Answer briefly and show the pandas code you used.")

# Round 2: the same question with the rules for units and revenue (rule 3, what an order is, does not matter here).
PRECISE = """orders_2025.csv in this folder has one row per order line.
Remove repeated rows first (rows identical in every column).
A negative Quantity is a return: returns stay in.
Delete no other rows: rows without CustomerID stay in.
Units = sum of Quantity. Revenue = sum of Quantity * UnitPrice.
Tell me (1) the product with the most units, with its units,
and (2) the month with the highest revenue, with its revenue.
Also print how many repeated rows you removed and how many are left.
Write a short pandas script with comments, run it, print all."""

# Round 3: a dashboard for the owner, with the rules of part 2, so its totals can be checked against notebook 2.
# Lines of at most 56 characters: the prompt sits on a slide and is copied from there.
DASHBOARD = """orders_2025.csv in this folder has one row per order line.
Build a Streamlit dashboard for the shop owner in app.py.
Rules: remove repeated rows first (identical in every
column). A negative Quantity is a return: returns stay in.
Delete no other rows. Revenue = Quantity * UnitPrice.
An order is an invoice whose number does not start with C.
Sidebar: choose countries, and a slider for the months.
Top: revenue, number of orders and units sold, filtered.
Charts: revenue by month, the 10 best products by units,
revenue by country. Below: the filtered rows as a table,
with a button to download them as CSV.
Test that app.py runs without errors, but do not start
it: tell me the command that starts it."""

# The extra round: the line an AI wrote (notebook 3, section 3), as a script, and the request to check it.
CHECK = """average_order_value.py should print the average order value
per country. Is it right? Make a tiny table with no repeated rows:
two orders (text invoice numbers, not starting with C) in the same
country, with different numbers of lines and positive totals. Work
it out by hand, run both the original line and your fix on exactly
these rows, and show all three results.
If it is wrong, fix it: keep drop_duplicates, then divide the
sum of Quantity * UnitPrice over a country's rows, returns
included (negative, their invoice starts with C), by the number
of different invoices of that country that do not start with C.
Edit average_order_value.py in place, keep the output sorted
highest first, and run python average_order_value.py."""

WRONG_SCRIPT = '''# average_order_value.py
# Written by an AI for the question: "What is the average order value per country?"
import pandas as pd

data = pd.read_csv("orders_2025.csv").drop_duplicates()      # remove repeated rows
data["Revenue"] = data["Quantity"] * data["UnitPrice"]      # the value of each order line

average_order_value = data.groupby("Country")["Revenue"].mean().sort_values(ascending=False)
print(average_order_value.round(2))
'''

# Round 4, word for word the prompt of the recorded answers in evidence/ai_answers/groups_*.json: no sentence about
# scaling, on purpose.
GROUPS = ("There is a CSV file customers.csv in this folder with one row per customer and the columns CustomerID, "
          "orders (number of orders in 2025) and value_per_order (revenue per order in euro). Split the customers "
          "into 4 groups with k-means from scikit-learn, using these two columns. You may run Python. Give the "
          "number of customers in each group and show the code you used.")

ROUNDS = {                              # one fresh folder per round: (the files the agent sees, the prompt)
    "1_quick": (["orders_2025.csv"], QUICK),
    "2_rules": (["orders_2025.csv"], PRECISE),
    "3_dashboard": (["orders_2025.csv"], DASHBOARD),
    "4_customers": (["customers.csv"], GROUPS),
    "5_check": (["orders_2025.csv", "average_order_value.py"], CHECK),
}
KMEANS_REFERENCE = "KMeans(n_clusters=4, random_state=0, n_init=10)"     # the settings of the group sizes we quote


def same(what, got, want):
    if got != want:
        sys.exit(f"{what}: the data gives {got!r}, evidence/results.json says {want!r}")


def n0(x):
    return f"{int(round(float(x))):,}"


def customers_table():
    """One row per customer with an account, as in notebook 3: orders, and revenue per order (rules 1 to 4)."""
    data = pd.read_csv(CSV, dtype={"InvoiceNo": str}).drop_duplicates()
    data["Revenue"] = data["Quantity"] * data["UnitPrice"]
    known = data[data["CustomerID"].notna()]
    table = pd.DataFrame({
        "orders": known[~known["InvoiceNo"].str.startswith("C")].groupby("CustomerID")["InvoiceNo"].nunique(),
        "revenue": known.groupby("CustomerID")["Revenue"].sum(),
    })
    table["value_per_order"] = (table["revenue"] / table["orders"]).round(10)       # no float noise in the file
    table.index = table.index.astype(int)
    return table.reset_index()[["CustomerID", "orders", "value_per_order"]]


def expected():
    """Every answer the four rounds should lead to, computed from the data and checked against the evidence."""
    raw = pd.read_csv(CSV, dtype={"InvoiceNo": str})
    raw_units = raw.groupby("Description")["Quantity"].sum().sort_values(ascending=False)
    same("raw: best product", raw_units.index[0], R["choices"][0]["best_product"])
    same("raw: its units", int(raw_units.iloc[0]), R["choices"][0]["best_units"])
    data = raw.drop_duplicates().copy()
    data["Revenue"] = data["Quantity"] * data["UnitPrice"]
    data["Month"] = pd.to_datetime(data["InvoiceDate"]).dt.month
    units = data.groupby("Description")["Quantity"].sum().sort_values(ascending=False)
    by_month = data.groupby("Month")["Revenue"].sum()
    same("our rules: best product", units.index[0], R["products"]["best"]["product"])
    same("our rules: its units", int(units.iloc[0]), R["products"]["best"]["units"])
    same("our rules: best month", int(by_month.idxmax()), R["months"]["best"]["number"])
    same("our rules: its revenue", round(float(by_month.max()), 2), R["months"]["best"]["revenue"])
    same("round 3: the dashboard's revenue, all countries and months", round(float(data["Revenue"].sum()), 2),
         R["revenue"]["net"])
    same("round 3: its orders", int(data[~data["InvoiceNo"].str.startswith("C")]["InvoiceNo"].nunique()),
         R["data"]["orders"])
    B = R["bug"]
    wrong = data.groupby("Country")["Revenue"].mean().sort_values(ascending=False).round(2)
    same("extra round: the wrong line's top country", wrong.index[0], B["country"])
    same("extra round: its value", float(wrong.iloc[0]), B["wrong_top"])
    orders = data[~data["InvoiceNo"].str.startswith("C")]
    right = (data.groupby("Country")["Revenue"].sum() / orders.groupby("Country")["InvoiceNo"].nunique()).round(2)
    same("extra round: the right value", float(right[B["country"]]), B["right_top"])
    same("extra round: every country, right", {k: float(v) for k, v in right.items()}, B["right"])
    same("extra round: every country, wrong", {k: float(v) for k, v in wrong.items()}, B["wrong"])
    same("extra round: the wrong line keeps the ranking", list(wrong.index),
         list(right.sort_values(ascending=False).index))
    lecturer_copy = ROOT / "evidence" / "customers_segments.csv"          # lecturer only: not on the course page
    if lecturer_copy.exists():
        mine = customers_table()
        theirs = pd.read_csv(lecturer_copy)[["CustomerID", "orders", "value_per_order"]]
        same("round 4: customers", mine["CustomerID"].tolist(), theirs["CustomerID"].tolist())
        same("round 4: orders", mine["orders"].tolist(), theirs["orders"].tolist())
        if (mine["value_per_order"] - theirs["value_per_order"]).abs().max() > 1e-9:
            sys.exit("round 4: value_per_order differs from evidence/customers_segments.csv")
    try:                                                    # the groups of round 4 on exactly the file students get
        from sklearn.cluster import KMeans
        from sklearn.preprocessing import StandardScaler
        X = customers_table()[["orders", "value_per_order"]]
        sizes = pd.Series(KMeans(4, random_state=0, n_init=10).fit_predict(StandardScaler().fit_transform(X)))
        same("round 4: group sizes with scaling", sorted(sizes.value_counts(), reverse=True),
             sorted(R["customers"]["sizes_scaled"], reverse=True))
    except ImportError:
        print("scikit-learn is missing: the group sizes of round 4 were not checked")
    return {"raw_units": int(raw_units.iloc[0]), "rows_after": len(data), "units_sold": int(data["Quantity"].sum()),
            "scaled": sorted(R["customers"]["sizes_scaled"], reverse=True),
            "unscaled": sorted((b["customers"] for b in R["customers"]["unscaled_bands"]), reverse=True)}


def write_round(folder, target):
    """The files of one round, in the folder target (made if needed)."""
    target = Path(target)
    target.mkdir(parents=True, exist_ok=True)
    for name in ROUNDS[folder][0]:
        if name == "orders_2025.csv":
            (target / name).write_bytes(CSV.read_bytes())
        elif name == "average_order_value.py":
            (target / name).write_text(WRONG_SCRIPT, encoding="utf-8", newline="\n")
        elif name == "customers.csv":
            customers_table().to_csv(target / name, index=False, lineterminator="\n")


def quote(text):
    return "```\n" + text.strip("\n") + "\n```"


def readme(E):
    C, P, M, B, T = R["choices"], R["products"]["best"], R["months"]["best"], R["bug"], R["bug"]["tiny"]
    four = "\n".join(f"| {c['choice']} | {c['best_product']} | {n0(c['best_units'])} | {c['best_month']} |" for c in C)
    return f"""# A coding agent on the shop data

In class you saw a coding agent, **GitHub Copilot**, answer the questions of notebook 2 live: the quick question, the
same question with our rules, and an interactive dashboard for the owner, built with Streamlit (round 4, customer
groups with k-means, if there was time). Here is how to repeat all four rounds on your own computer, with Copilot or
any other coding agent (Claude Code, Codex, Antigravity), and one extra round: a line an AI wrote that runs and is
wrong. Every round has a check, so you know whether the agent was right.

## Set up once

1. **Python** from [python.org](https://www.python.org/downloads/) (on Windows tick *Add python.exe to PATH*), then in
   a terminal: `python -m pip install pandas scikit-learn streamlit`. The agent runs its code with this Python.
2. **A coding agent.** GitHub Copilot is free for verified students as **Copilot Student**: verify at
   [GitHub Education]({EDUCATION_URL}) with your university e-mail address, then get the app at
   [{COPILOT_URL.replace('https://', '')}]({COPILOT_URL}).
3. **One new, empty folder per round, outside this repository**, holding only the files the round names, under
   their original names (on a file's GitHub page: **Download raw file**). Open that folder in the agent and start a new
   session for every round. An agent reads what is around it: this repository holds the answers, and a folder of an
   earlier round holds the scripts that agent wrote.
4. **Course data only.** What you type, and the files the agent reads, may go to the provider.

## Round 1: the quick question

Folder `1_quick`: [orders_2025.csv](../data/orders_2025.csv). Type exactly this:

{quote(QUICK)}

Then trace the code that produced its **final** answer (an agent often tries things while it explores): which rows
feed the final calculation? Did it keep or drop the repeated rows, the returns (negative Quantity), the guests (no
CustomerID)? Did it count units or revenue, and did it tell you? Compare its product **and its units** with the four
rows below (three rows have the same product: the units tell them apart), and its month only if it ranked the months
by revenue; if none matches, name the choice that differs.

| How the data was cleaned | Best product by units | Units | Best month by revenue |
|---|---|---|---|
{four}

## Round 2: the same question with our rules

Folder `2_rules`: [orders_2025.csv](../data/orders_2025.csv) again, in a new folder. New session:

{quote(PRECISE)}

Check: **{P['product']}** with **{n0(P['units'])}** units, month **{M['number']}** with **{M['revenue']:,.2f}** euro,
and **{n0(R['data']['repeated_rows'])} repeated rows removed, {n0(E['rows_after'])} rows left**. Read its sentences too:
do they say the same as its printed numbers?

## Round 3: a dashboard for the owner

Folder `3_dashboard`: [orders_2025.csv](../data/orders_2025.csv) again. New session:

{quote(DASHBOARD)}

Then start it yourself in a terminal in that folder: `python -m streamlit run app.py`. The dashboard opens in your
browser, on your own computer (`localhost:8501`); `Ctrl+C` in the terminal stops it. Play with the filters: every
change runs the script again.

Check: with **all countries and all twelve months** chosen, it must show a revenue of **{R['revenue']['net']:,.2f}**
euro and **{n0(R['data']['orders'])}** orders, the numbers of notebook 2, and **{n0(E['units_sold'])}** units sold. The
chart of the best products must have **{P['product']}** at the top with **{n0(P['units'])}** units, and the month
chart **month {M['number']}** highest, with **{M['revenue']:,.2f}** euro. A dashboard can look perfect and still count
wrongly: if a number differs, ask the agent which rows it left out or counted twice.

## Round 4: customer groups

Folder `4_customers`: [customers.csv](customers.csv). New session:

{quote(GROUPS)}

The prompt does not mention scaling, on purpose: look for `StandardScaler` in the code. Our reference results with
`{KMEANS_REFERENCE}`: with scaling the four groups have {', '.join(map(str, E['scaled']))} customers; without it
{', '.join(map(str, E['unscaled']))}, bands of order value, where a regular with twelve orders a year sits with a
one-time buyer. Other settings (another `random_state`, `n_init="auto"`) can give other sizes; what matters is
whether both columns were scaled before the distances were measured. Notebook 3, section 4, explains why.

## An extra round: is this line right?

Folder `5_check`: [orders_2025.csv](../data/orders_2025.csv) and [average_order_value.py](average_order_value.py).
First run it yourself in a terminal in that folder (`python average_order_value.py`): would you trust it? Then, in a
new session:

{quote(CHECK)}

Check: the agent must show three results for its tiny table, all on the same rows, with no repeated rows: by hand,
the original line, the fix. The fix must equal the result by hand and the original line must not. If a result is missing, the fix misses the hand result, or the
original line matches it, ask once for a fresh test: two orders with text invoice numbers that do not start with C, in
one country, with different numbers of lines after removing repeated rows. If that fails too, use our own example: one country, two orders of
{T['order_values'][0]} and {T['order_values'][1]} euro, the first with three order lines: by hand
{T['mean_order_value']:g}, the line says {T['mean_of_lines']:g}, because it averages rows, not orders. The agent's
tiny table will have other numbers. The repaired script gives **{B['country']} {B['right_top']:.2f}** at the top; the
wrong one said {B['wrong_top']:.2f}.

Always run `python average_order_value.py` yourself after the fix: it must print exactly seven rows, one per country,
and **all seven** must match the column `revenue_per_order` of notebook 2, section 5.3, country by country (the two
tables are sorted differently). If it crashes, prints nothing or any value differs, read the
fix: the top of the division must add up every row left after `drop_duplicates`, returns included; the bottom must
count the different invoices that do not start with C. Agents follow the words of a prompt closely: in our rehearsals
one left the C invoices out and another put the repeated rows back in. If you cannot repair it, the calculation of
notebook 2, section 5.3, is the right one.

## The three checks

1. **Read it:** which rows feed the final number?
2. **Test it small:** a tiny table you can work out by hand.
3. **Compare it:** with a number you know, here the checks above.

`python3 scripts/build_agent_demo.py` writes this folder and checks every number above against the data.
"""


def main():
    E = expected()
    OUT.mkdir(exist_ok=True)
    (OUT / "average_order_value.py").write_text(WRONG_SCRIPT, encoding="utf-8", newline="\n")         # the extra round
    customers_table().to_csv(OUT / "customers.csv", index=False, lineterminator="\n")
    (OUT / "README.md").write_text(readme(E), encoding="utf-8", newline="\n")
    print("wrote agent_demo/ (README.md, average_order_value.py, customers.csv); every answer matches the evidence")


if __name__ == "__main__":
    main()
