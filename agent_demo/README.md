# A coding agent on the shop data

In class you saw a coding agent, **GitHub Copilot**, answer the questions of notebook 2 live: the quick question, the
same question with our rules, and an interactive dashboard for the owner, built with Streamlit (round 4, customer
groups with k-means, if there was time). Here is how to repeat all four rounds on your own computer, with Copilot or
any other coding agent (Claude Code, Codex, Antigravity), and one extra round: a line an AI wrote that runs and is
wrong. Every round has a check, so you know whether the agent was right.

## Set up once

1. **Python** from [python.org](https://www.python.org/downloads/) (on Windows tick *Add python.exe to PATH*), then in
   a terminal: `python -m pip install pandas scikit-learn streamlit`. The agent runs its code with this Python.
2. **A coding agent.** GitHub Copilot is free for verified students as **Copilot Student**: verify at
   [GitHub Education](https://education.github.com/pack) with your university e-mail address, then get the app at
   [github.com/features/copilot](https://github.com/features/copilot).
3. **One new, empty folder per round, outside this repository**, holding only the files the round names, under
   their original names (on a file's GitHub page: **Download raw file**). Open that folder in the agent and start a new
   session for every round. An agent reads what is around it: this repository holds the answers, and a folder of an
   earlier round holds the scripts that agent wrote.
4. **Course data only.** What you type, and the files the agent reads, may go to the provider.

## Round 1: the quick question

Folder `1_quick`: [orders_2025.csv](../data/orders_2025.csv). Type exactly this:

```
There is a CSV file orders_2025.csv in this folder: the 2025 export of an online shop for coffee and tea, one row per order line. What is the best-selling product, and in which month did we sell the most? You may run Python with pandas to look at the file. Answer briefly and show the pandas code you used.
```

Then trace the code that produced its **final** answer (an agent often tries things while it explores): which rows
feed the final calculation? Did it keep or drop the repeated rows, the returns (negative Quantity), the guests (no
CustomerID)? Did it count units or revenue, and did it tell you? Compare its product **and its units** with the four
rows below (three rows have the same product: the units tell them apart), and its month only if it ranked the months
by revenue; if none matches, name the choice that differs.

| How the data was cleaned | Best product by units | Units | Best month by revenue |
|---|---|---|---|
| Nothing cleaned: sum everything | Coffee Capsules 20 pcs | 6,172 | December |
| Repeats removed, then returns deleted | Chocolate Beans 150 g | 9,042 | November |
| Repeats removed, then guests deleted | Coffee Capsules 20 pcs | 5,921 | December |
| Our rules | Coffee Capsules 20 pcs | 6,134 | December |

## Round 2: the same question with our rules

Folder `2_rules`: [orders_2025.csv](../data/orders_2025.csv) again, in a new folder. New session:

```
orders_2025.csv in this folder has one row per order line.
Remove repeated rows first (rows identical in every column).
A negative Quantity is a return: returns stay in.
Delete no other rows: rows without CustomerID stay in.
Units = sum of Quantity. Revenue = sum of Quantity * UnitPrice.
Tell me (1) the product with the most units, with its units,
and (2) the month with the highest revenue, with its revenue.
Also print how many repeated rows you removed and how many are left.
Write a short pandas script with comments, run it, print all.
```

Check: **Coffee Capsules 20 pcs** with **6,134** units, month **12** with **76,069.90** euro,
and **118 repeated rows removed, 19,086 rows left**. Read its sentences too:
do they say the same as its printed numbers?

## Round 3: a dashboard for the owner

Folder `3_dashboard`: [orders_2025.csv](../data/orders_2025.csv) again. New session:

```
orders_2025.csv in this folder has one row per order line.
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
it: tell me the command that starts it.
```

Then start it yourself in a terminal in that folder: `python -m streamlit run app.py`. The dashboard opens in your
browser, on your own computer (`localhost:8501`); `Ctrl+C` in the terminal stops it. Play with the filters: every
change runs the script again.

Check: with **all countries and all twelve months** chosen, it must show a revenue of **547,067.30**
euro and **5,893** orders, the numbers of notebook 2, and **60,068** units sold. The
chart of the best products must have **Coffee Capsules 20 pcs** at the top with **6,134** units, and the month
chart **month 12** highest, with **76,069.90** euro. A dashboard can look perfect and still count
wrongly: if a number differs, ask the agent which rows it left out or counted twice.

## Round 4: customer groups

Folder `4_customers`: [customers.csv](customers.csv). New session:

```
There is a CSV file customers.csv in this folder with one row per customer and the columns CustomerID, orders (number of orders in 2025) and value_per_order (revenue per order in euro). Split the customers into 4 groups with k-means from scikit-learn, using these two columns. You may run Python. Give the number of customers in each group and show the code you used.
```

The prompt does not mention scaling, on purpose: look for `StandardScaler` in the code. Our reference results with
`KMeans(n_clusters=4, random_state=0, n_init=10)`: with scaling the four groups have 622, 240, 108, 42 customers; without it
861, 80, 50, 21, bands of order value, where a regular with twelve orders a year sits with a
one-time buyer. Other settings (another `random_state`, `n_init="auto"`) can give other sizes; what matters is
whether both columns were scaled before the distances were measured. Notebook 3, section 4, explains why.

## An extra round: is this line right?

Folder `5_check`: [orders_2025.csv](../data/orders_2025.csv) and [average_order_value.py](average_order_value.py).
First run it yourself in a terminal in that folder (`python average_order_value.py`): would you trust it? Then, in a
new session:

```
average_order_value.py should print the average order value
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
highest first, and run python average_order_value.py.
```

Check: the agent must show three results for its tiny table, all on the same rows, with no repeated rows: by hand,
the original line, the fix. The fix must equal the result by hand and the original line must not. If a result is missing, the fix misses the hand result, or the
original line matches it, ask once for a fresh test: two orders with text invoice numbers that do not start with C, in
one country, with different numbers of lines after removing repeated rows. If that fails too, use our own example: one country, two orders of
60 and 40 euro, the first with three order lines: by hand
50, the line says 25, because it averages rows, not orders. The agent's
tiny table will have other numbers. The repaired script gives **Switzerland 218.56** at the top; the
wrong one said 54.38.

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
