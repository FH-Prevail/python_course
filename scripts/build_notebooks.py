# -*- coding: utf-8 -*-
"""build_notebooks.py - the three Colab notebooks of "A Walk Through Python For Data Analysts".

Every notebook is written from the cell lists below. Numbers in the text and in the # CHECK
lines are placeholders «path.to.value» filled from evidence/results.json, so they always
match what the data says. scripts/verify_notebooks.py runs the finished notebooks like Colab
and compares every CHECK line with what the cell printed.

    python3 analysis/build_evidence.py      # writes evidence/results.json
    python3 scripts/build_notebooks.py      # writes notebooks/*.ipynb (without outputs)
    python3 scripts/verify_notebooks.py     # runs them and checks the CHECK lines
"""
import json
import re
from pathlib import Path

import nbformat

ROOT = Path(__file__).resolve().parents[1]
REPO = "FH-Prevail/python_course"          # the public course page: change it here only
RAW = f"https://raw.githubusercontent.com/{REPO}/main"
COURSE = "A Walk Through Python For Data Analysts · Sina Mirshahi, FH OÖ Campus Steyr"
NAMES = {1: "1_python_basics.ipynb", 2: "2_analyse_the_shop.ipynb", 3: "3_ai_writes_the_code.ipynb"}
TITLES = {1: "1 · Python Basics", 2: "2 · Analyse The Shop By Hand", 3: "3 · Let The AI Write The Code"}
EVIDENCE = json.loads((ROOT / "evidence" / "results.json").read_text(encoding="utf-8"))

# The four rules of the shop data, in the words every notebook and slide uses.
RULES = [
    "Remove repeated rows first.",
    "A row with a negative Quantity is a return. Returns stay in: units and revenue count after returns.",
    "An order is an invoice whose number does not start with C.",
    "Rows without CustomerID stay in. Leave them out only for questions about customers.",
]

# What a chat AI needs to know about the table (notebook 3, and the slide on prompts).
CONTEXT = ("I work in Google Colab with pandas. My table raw is the 2025 export of an online shop for coffee and tea, "
           "one row per order line. Columns: InvoiceNo (text; an invoice that starts with C is a return), StockCode, "
           "Description (the product name), Quantity (negative for a return), InvoiceDate (text, like 2025-03-14 10:32), "
           "UnitPrice (euro), CustomerID (empty for guests), Country. A second table, data, is raw without its repeated "
           "rows; there InvoiceDate is a real date, and two columns are added: Month (1 to 12) and Revenue "
           "(Quantity * UnitPrice). A third table, orders, holds the rows of data whose InvoiceNo does not start with C. "
           "Do not change raw, data or orders: use new names for your results. Write short pandas code with comments.")

QUICK = "What is the best-selling product in raw, and in which month did we sell the most?"

PRECISE = """Use the table data, not raw: its repeated rows are already removed.
In data, InvoiceDate is a date; Month (1 to 12) and Revenue exist.
Rules: a row with a negative Quantity is a return and stays in.
Do not delete any rows, and do not change the tables raw and data.
Units sold = sum of Quantity. Revenue = sum of Quantity * UnitPrice.
Tell me (1) the product with the most units sold, with its units, and
(2) the month with the highest revenue, with its revenue.
Write short pandas code with comments and print both answers."""

REPAIR = ("This line averages order lines. I need the revenue per order for each country: the sum of Revenue over all rows "
          "of data (returns stay in, they are negative), divided by the number of different InvoiceNo that do not start "
          "with C. Leave the C invoices out only when you count the orders. Do not change the table data.")

KMEANS = """I have a pandas table customers with one row per customer. Use two of its columns:
orders (number of orders in 2025) and value_per_order (revenue per order in euro).
Split the customers into 4 groups with k-means from scikit-learn, using these two columns.
Put both columns on the same scale first (StandardScaler) and use random_state=0.
Keep the table customers as it is and only add a new column customers["group"]
with the group number; store the scaled values under another name.
Print for each group: the number of customers, the average orders and the average value_per_order.
Then draw a scatter plot with orders on the horizontal axis and
value_per_order on the vertical axis, coloured by group."""

PICTURE = """Load the sample picture with sklearn.datasets.load_sample_image("flower.jpg").
Use k-means to reduce it to 8 colours: every pixel gets the colour of its group centre.
Fit k-means on 2,000 random pixels to keep it fast, then show the original and the
8-colour picture side by side with matplotlib."""


def colab(n):
    return f"https://colab.research.google.com/github/{REPO}/blob/main/notebooks/{NAMES[n]}"


def md(text):
    return {"type": "markdown", "src": text.strip("\n")}


def code(text, form=False):
    """form: Colab shows only the #@title line until you open it."""
    return {"type": "code", "src": text.strip("\n"), "form": form}


def value(path):
    node = EVIDENCE
    for key in path.split("."):
        node = node[int(key)] if isinstance(node, list) else node[key]
    if isinstance(node, bool) or not isinstance(node, (int, float)):
        return str(node)
    if isinstance(node, int):
        return f"{node:,}"
    return f"{node:,.1f}" if abs(node - round(node, 1)) < 1e-9 else f"{node:,.2f}"


def fill(text):
    text = text.replace("@RAW@", RAW).replace("@REPO@", REPO)
    return re.sub(r"«([^»]+)»", lambda m: value(m.group(1)), text)


def quote(prompt):
    """A prompt as a block the student can copy."""
    return "```\n" + prompt + "\n```"


def header(n, intro):
    return md(f"""
# {TITLES[n]}

<a href="{colab(n)}" target="_parent"><img src="https://colab.research.google.com/assets/colab-badge.svg" alt="Open In Colab"/></a>

*{COURSE}*

{intro}

**How to work with this notebook**

1. In Colab choose **File, Save a copy in Drive**. Your copy keeps your changes; this original never changes.
2. Run a cell with **Shift + Enter** (or the round play button on its left). Run the cells from the top, one after the other.
3. Read what appears under each cell before you go on.
4. The cells of a notebook share their names and values. If a name is missing or a `# CHECK` differs, run the cells above again from the top (**Runtime, Run before**).

| Label | Meaning |
|---|---|
| `# CHECK` | what you should see when the cell has run |
| **Your turn**, **Task** | a small task; write your code in the empty cell below it |
| **Our answer** | a closed cell with our code: click **Show code** after you tried; if your own code worked, you can skip it |
| **At home** | the last part of the notebook, its cells marked `# AT HOME`: practice for after the session |
""")


# Everything we skip in class sits in the last part of each notebook, after this heading.
HOME_INTRO = {
    1: "Everything we skipped in class, in the order of the sections above: more on each building block, clean code, "
       "and Your turn 2, 4 and 5.",
    2: "Everything we skipped in class, in the order of the sections above: the whole table explored, the returns and "
       "the guests counted, the chart by month, and tasks A and B.",
    3: "Sections 4 to 6: an AI writes code you could not write yet (k-means for customer groups and for a picture), "
       "and an AI explains code to you.",
}


def home(n):
    return md(f"""
# At home: practice after the session

{HOME_INTRO[n]}

These cells use the names and tables of the class part. Run the notebook from the top first: click into the next cell, then **Runtime, Run before**.
""")


LOAD = '''
# Way 1, a link: pandas reads the file straight from its address on GitHub. Nothing to set up.
FILE = "@RAW@/data/orders_2025.csv"
if Path("data/orders_2025.csv").exists():        # outside Colab: a data folder next to the notebook is used first
    FILE = "data/orders_2025.csv"
'''.strip("\n")

# ============================================================================================ notebook 1
NB1 = [
    header(1, """
**Part 1 of the session.** Python has five building blocks: variables, lists, conditions, loops and functions. Here you meet each one in a small cell, change it and check your result. Nothing needs to be installed, and you cannot break anything: if something looks odd, run the cells again from the top.
"""),
    md("## 0. Your first cell"),
    code('''
# Click into this cell and press Shift + Enter.
print("Hello, World!")
# CHECK: Hello, World!
'''),
    md("""
You just ran a program. `print(...)` shows something on the screen. A line that starts with `#` is a **comment**: Python ignores it, people read it.
"""),
    md("""
## 1. Variables and data types

A **variable** is a name for a value. Four simple types cover most of what you will do.
"""),
    code('''
product = "Espresso Beans 250 g"    # text: str (a "string"), always in quotes
quantity = 3                        # a whole number: int
unit_price = 8.90                   # a number with decimals: float (with a point, not a comma)
in_stock = True                     # yes or no: bool (True or False)

print(type(product), type(quantity), type(unit_price), type(in_stock))
# CHECK: <class 'str'> <class 'int'> <class 'float'> <class 'bool'>
'''),
    code('''
total = quantity * unit_price
print(product, "x", quantity, "=", total)
print(product, "x", quantity, "=", round(total, 2))
# CHECK: Espresso Beans 250 g x 3 = 26.7
'''),
    md("""
The first line shows `26.700000000000003`. Nothing is broken: a computer stores decimals in binary and cannot hit every decimal exactly. `round(total, 2)` rounds to two decimals, here to cents.
"""),
    md("**Your turn 1**. A customer buys 4 Moka Pots at 29.90 euro each. Make two variables and print the total."),
    code("# your code here\n"),
    code('''
#@title Our answer (open after you tried)
quantity = 4
unit_price = 29.90
print("Total:", round(quantity * unit_price, 2))
# CHECK: Total: 119.6
''', form=True),
    md("""
## 2. Lists and strings

A **list** holds several values in order, in square brackets. Python counts positions **from 0**.
"""),
    code('''
data = [1, 4, 3, "john", 44, 10]

print(data[0])      # the first item
print(data[3])      # the fourth item
print(data[-1])     # the last item: -1 counts from the end
print(data[2:4])    # a slice: from position 2 up to, but not including, position 4
print(len(data))    # how many items
# CHECK: 1, john, 10, [3, 'john'], 6
'''),
    md("""
Every item has two positions: one counted from the front, starting at 0, and one counted from the end, starting at -1. A slice stops **before** its end position, so `data[2:4]` takes positions 2 and 3.

| Item | `1` | `4` | `3` | `"john"` | `44` | `10` |
|---|---|---|---|---|---|---|
| Position | 0 | 1 | 2 | 3 | 4 | 5 |
| From the end | -6 | -5 | -4 | -3 | -2 | -1 |
"""),
    md("""
## 3. Conditions

A program decides with `if`. Mind the **colon** at the end of the `if` line and the **indentation** (four spaces) below it: the indented lines belong to the condition. `==` compares two values, `=` gives a name to a value.
"""),
    code('''
x = 7
if x > 5:
    print("x is greater than 5")
elif x == 5:
    print("x is 5")
else:
    print("x is less than 5")
# CHECK: x is greater than 5
'''),
    md("**Your turn 3**. In our shop data a negative quantity is a return. Set `quantity = -2` and print `return` for a negative quantity and `sale` otherwise."),
    code("# your code here\n"),
    code('''
#@title Our answer (open after you tried)
quantity = -2
if quantity < 0:
    print("return")
else:
    print("sale")
# CHECK: return
''', form=True),
    md("""
## 4. Loops

A loop repeats lines. `for` takes the items of a list one after the other.
"""),
    code('''
my_list = [1, 2, 3, 4]
for i in my_list:
    print(i)
'''),
    code('''
quantities = [2, 1, -1, 4]          # four order lines; one is a return
units = 0
for q in quantities:
    units = units + q
print("units after returns:", units)
# CHECK: units after returns: 6
'''),
    md("""
What the loop does, round by round:

| Round | `q` | `units` after the round |
|---|---|---|
| start | | 0 |
| 1 | 2 | 2 |
| 2 | 1 | 3 |
| 3 | -1 | 2 |
| 4 | 4 | 6 |

That is the whole idea of adding up a column. In notebook 2 pandas does it for a whole table, without a loop.
"""),
    md("""
## 5. Functions

A function is a small machine: values go in, a result comes out. You write it once with `def` and use it as often as you like.
"""),
    code('''
def line_total(quantity, unit_price):
    """The value of one order line in euro."""
    return round(quantity * unit_price, 2)

print(line_total(3, 8.90))
print(line_total(-1, 29.90))        # a return has a negative value
# CHECK: 26.7 and -29.9
'''),
    md("""
- `def` starts the function, then come its name, its inputs in brackets and a colon. The indented lines below are its body.
- `return` hands the result back.
- The text in triple quotes says what the function does.
- Functions you did not write work the same way: `print()`, `round()`, `len()`.
"""),
    md("""
## 6. Put it together: three order lines

*Run this combined example at home.*

Here all five building blocks work together: variables, a list, a loop, a condition and the function `line_total` from section 5.

One new thing first. Several values that belong together can sit in round brackets, and Python can hand them to several names in one line:
"""),
    code('''
line = ("Tea Infuser", 2, 6.90)                 # three values that belong together
description, quantity, unit_price = line        # Python gives them to the three names, in order
print(description, quantity, unit_price)
# CHECK: Tea Infuser 2 6.9
'''),
    md("The loop below does exactly this for every item of the list `lines`: two sales and a return."),
    code('''
lines = [
    ("Espresso Beans 250 g", 2, 8.90),
    ("Paper Filters 100 pcs", 1, 3.90),
    ("Tea Infuser", -1, 6.90),              # a return
]

total = 0
for description, quantity, unit_price in lines:     # each item of the list has three parts
    value = line_total(quantity, unit_price)
    if quantity < 0:
        kind = "return"
    else:
        kind = "sale"
    print(description, quantity, value, kind)
    total = total + value

print("Net total:", round(total, 2))                # the sales minus the return
# CHECK: Net total: 14.8
'''),
    md("""
In notebook 2, pandas calculates the revenue of all «data.rows» cleaned order lines at once, in one line and without a loop.
"""),
    md("""
## 7. Libraries, and what to do with an error

A **library** is ready-made code that you bring in with `import`. Python ships with many (the standard library); thousands more, such as pandas, are installed with `pip install pandas`. Colab has the common ones installed already.

**Errors are normal.** Read the **last line** first: it names the kind of error and the reason.

```
NameError: name 'quantity' is not defined
```

This one means: you used a name before it had a value. Often it is a typo, or a cell further up was not run yet.

In Colab the buttons **Explain error** and **Fix error** appear under an error. Read the explanation before you accept a fix: that is how you learn from it. Notebook 3 is about working with such an assistant.

| Building block | In one line |
|---|---|
| Variable | `quantity = 3` gives a value a name |
| List | `[2, 1, -1, 4]` holds values in order, counted from 0 |
| Condition | `if quantity < 0:` decides |
| Loop | `for q in quantities:` repeats |
| Function | `def line_total(quantity, unit_price):` packs steps you reuse |
"""),
]

NB1_HOME = [
    md("""
## More on section 1: variables

Python is **dynamically typed**: the type belongs to the value, not to the name. The same name can hold a number now and a text later.
"""),
    code('''
x = 5
print(x, type(x))
x = "John"
print(x, type(x))
# CHECK: John <class 'str'>
'''),
    md("""
## More on section 2: strings, lists and dictionaries

You can index and slice a **string** (text) like a list. It also brings its own tools, which you call with a dot. Unlike a list, a string cannot be changed in place: `name.upper()` gives you a new string and leaves `name` as it was.
"""),
    code('''
name = "hello my name is Sina"

print(name[0])
print(name[9:13])
print(name.upper())
print(name.title())
print(name.split())     # a list of the words
print(len(name))
# CHECK: 21
'''),
    md("A list has tools of its own too, and `min`, `max`, `sum` and `sorted` work on a whole list:"),
    code('''
prices = [24.90, 8.90, 12.90]
prices.append(3.90)                 # add an item at the end
print(prices)
print("cheapest:", min(prices), " dearest:", max(prices), " sum:", round(sum(prices), 2))
print(sorted(prices))
# CHECK: cheapest: 3.9  dearest: 24.9  sum: 50.6
'''),
    md("A **dictionary** looks a value up by its name (the key) instead of its position. One order line could look like this:"),
    code('''
order_line = {"product": "Moka Pot", "quantity": 2, "unit_price": 29.90}
print(order_line["product"], order_line["quantity"] * order_line["unit_price"])
# CHECK: Moka Pot 59.8
'''),
    md("**Your turn 2**. Print the last four characters of `name`. Then print the two middle prices of `sorted(prices)`."),
    code("# your code here\n"),
    code('''
#@title Our answer (open after you tried)
print(name[-4:])
print(sorted(prices)[1:3])
# CHECK: Sina and [8.9, 12.9]
''', form=True),
    md("""
## More on section 3: conditions

For Python almost everything counts as true. Only "nothing" counts as false: `0`, an empty text, an empty list.
"""),
    code('''
print(bool(4), bool("beer"), bool(0), bool(""), bool([]))
if "beer":
    print("nice")
# CHECK: True True False False False
'''),
    md("`and` needs both conditions to be true, `or` only one of them:"),
    code('''
x = 19
y = 4
if x > 10 and y < 3:
    print("both are true")
elif x > 10 or y < 3:
    print("one of them is true")
# CHECK: one of them is true
'''),
    md("""
## More on section 4: loops

`while` is the other kind of loop: it repeats as long as a condition is true.
"""),
    code('''
x = 0
while x < 5:
    print(x)
    x += 1          # short for x = x + 1; without this line the loop would never end
'''),
    md("`range(3)` counts 0, 1, 2: handy when you need the position of an item. `quantities` comes from section 4."),
    code('''
for i in range(3):                  # range(3) counts 0, 1, 2
    print("line", i, "has quantity", quantities[i])
'''),
    md("**Your turn 4**. Count the returns in `quantities` with a loop and an `if`."),
    code("# your code here\n"),
    code('''
#@title Our answer (open after you tried)
returns = 0
for q in quantities:
    if q < 0:
        returns += 1
print("returns:", returns)
# CHECK: returns: 1
''', form=True),
    md("""
## More on section 5: functions

You know functions from maths: f(x) = x + x/2 + 10. In Python it looks like this:
"""),
    code('''
def my_function(x):
    result = x + (x / 2) + 10
    return result

print(my_function(5))
print(my_function(20))
# CHECK: 17.5 and 40.0
'''),
    md("**Your turn 5**. Write a function `price_after_discount(price, percent)` that returns the price after a discount, rounded to cents. Test it with 49.90 euro and 10 percent."),
    code("# your code here\n"),
    code('''
#@title Our answer (open after you tried)
def price_after_discount(price, percent):
    """The price in euro after a discount given in percent."""
    return round(price * (1 - percent / 100), 2)

print(price_after_discount(49.90, 10))
# CHECK: 44.91
''', form=True),
    md("""
## Clean code

Code is read far more often than it is written, by you in three months and by the AI you ask for help. Both cells below do the same. Which one would you rather find?
"""),
    code('''
num = 3.14
r = 3
ms = r * r * num
print(round(ms, 2))
'''),
    code('''
pi = 3.14
radius = 3
area = pi * radius * radius         # area of a circle
print(round(area, 2))
# CHECK: 28.26
'''),
    md("""
Three habits from [PEP 8](https://peps.python.org/pep-0008/), the style guide of Python:

- **Names that say what the value is**, in lowercase with underscores: `surface_area = 10`.
- **Spaces** around operators and after commas: `scores = [1, 2, 3, 4]`.
- **A comment** where the code is not obvious.
"""),
    md("""
## More on section 7: two libraries

`math` and `random` come with Python: you only import them.
"""),
    code('''
import math
print(math.sqrt(16))

import random
print(random.choice(["coffee", "tea"]))
# CHECK: 4.0
'''),
]

# ============================================================================================ notebook 2
NB2 = [
    header(2, """
**Part 2 of the session.** You are the new analyst of **Dachs Kaffee & Tee**, an invented online shop for coffee, tea and the gear around them. The owner has three questions about 2025:

> **What sells best? When do we sell? Where do we sell?**

You have one file: the export of every order line of the year. In this notebook you answer the questions by hand with pandas, step by step, along the flow of every analysis: **load, explore, clean, transform, analyse, visualise**. You run the cells and read the results; you do not need to write code from scratch.

The shop and its customers are invented. The file has the same eight columns as the well-known Online Retail data set, so what you learn here carries over.
"""),
    md("""
## 1. Load: three ways to bring data into Colab

Colab runs on a computer at Google, not on yours. A file has to get there before pandas can read it.

| Way | What you do | Is the file still there next time? | Good for |
|---|---|---|---|
| **1. A link** | nothing: pandas reads the file from its web address | yes, it stays on the web | public data, like our course data |
| **2. Upload** | click the **folder icon** on the left and drag the file into the panel | no, it is deleted when the session ends | a quick look at a file from your computer |
| **3. Google Drive** | put the file into your Drive and connect the Drive to the notebook | yes, it stays in your Drive | your own project |

**Today we use way 1**, so the cell runs as it is. For way 2 or 3 you need the file on your computer first: open [orders_2025.csv on GitHub](https://github.com/@REPO@/blob/main/data/orders_2025.csv) and click **Download raw file**.
"""),
    code('''
# Start here: run this cell first.
from pathlib import Path
import pandas as pd
import matplotlib.pyplot as plt

''' + LOAD + '''

# Way 2, upload: click the folder icon on the left and drag orders_2025.csv into the panel.
# Then delete the # in front of the next line and run this cell again.
# FILE = "orders_2025.csv"

# Way 3, Google Drive: put orders_2025.csv into "My Drive". Then delete the # in front of the
# next three lines and run this cell again. Colab asks for your permission first.
# from google.colab import drive
# drive.mount("/content/drive")
# FILE = "/content/drive/MyDrive/orders_2025.csv"

raw = pd.read_csv(FILE)         # the export exactly as it came: we never change it
data = raw.copy()               # the copy we work on
print(f"Ready: {len(data):,} rows, {data.shape[1]} columns")
# CHECK: Ready: «data.rows_raw» rows, «data.columns» columns
'''),
    md("""
`pd` is the short name everybody gives to pandas. `data` is a **DataFrame**: a table with named columns, like a sheet in Excel that you steer with code.

## 2. Explore: look before you calculate
"""),
    code('''
data.head(10)       # the first ten rows
'''),
    md("""
One row is one **order line**: one product on one invoice.

| Column | Meaning |
|---|---|
| `InvoiceNo` | the invoice number; several rows share it when an order has several products |
| `StockCode`, `Description` | the product code and its name |
| `Quantity` | how many units |
| `InvoiceDate` | day and time of the invoice |
| `UnitPrice` | price of one unit in euro |
| `CustomerID` | the customer number |
| `Country` | where the customer lives |

### A DataFrame in two moves

Square brackets pick from a DataFrame. With a **column name** inside they pick one column. With a **condition** inside they pick the **rows** where the condition is true. The next sections use both moves all the time.
"""),
    code('''
print(data["Quantity"].head(3))         # a column: its first three values
data[data["Quantity"] < 0].head(3)      # the rows where the condition is true: the first three with a negative Quantity
# CHECK: the first three negative quantities: -1, -4 and -3
'''),
    md("""
What is odd about these three rows? Look before you read on: the quantity is negative, the invoice number starts with `C`, and the first row has no `CustomerID` (`NaN` means "no value"). Section 3 decides what to do with such rows.
"""),
    md("""
Two more tools look at the whole table at once, `info()` and `describe()`; you run them at home, in the last part of this notebook. They show three things we come back to in section 3:

- `CustomerID` has fewer values than the table has rows: some are **missing**.
- `InvoiceDate` is text for pandas, not a date yet.
- The smallest `Quantity` is **«data.quantity_min»** and the largest **«data.quantity_max»**. A negative quantity, and six thousand units on one line?
"""),
    md("""
## 3. Clean: three decisions

Cleaning is not a habit, it is a **decision**. Each of the next steps changes the answers, so we take each one on purpose and write it down as a rule.

### 3.1 Repeated rows
"""),
    code('''
repeated = data[data.duplicated()]                      # rows that are an exact copy of a row further up
print(len(repeated), "repeated rows")
print(repeated["InvoiceDate"].str[:10].value_counts())  # on which days?
# CHECK: «data.repeated_rows» repeated rows
'''),
    md("""
Every row of 17 and 18 March is in the file twice: the export ran twice for these two days. In this shop a product appears only once on an invoice, so an exact copy is never a real second sale.

> **Rule 1: remove repeated rows first.**
"""),
    code('''
data = data.drop_duplicates()
print(f"{len(data):,} rows left")
# CHECK: «data.rows» rows left
'''),
    md("### 3.2 Dates"),
    code('''
data["InvoiceDate"] = pd.to_datetime(data["InvoiceDate"])   # text becomes a real date
data["Month"] = data["InvoiceDate"].dt.month                # a new column: 1 for January to 12 for December
print(data["InvoiceDate"].min(), "to", data["InvoiceDate"].max())
# CHECK: «data.first_day» to «data.last_day»
'''),
    md("""
### 3.3 Returns

A negative quantity is a **return**: the customer sent something back or cancelled an order. Returns are booked on an invoice of their own, and its number starts with `C`. Now the two extreme rows:
"""),
    code('''
data[data["Quantity"].abs() >= 1000]        # .abs() ignores the sign
# CHECK: «cancelled.quantity» units of «cancelled.product», ordered on «cancelled.day» and cancelled on «cancelled.back_day»
'''),
    md("""
Somebody ordered «cancelled.quantity» packs of «cancelled.product» on 12 November and cancelled two days later. If we deleted the negative rows as "wrong data", this order would count as a sale of «cancelled.value_eur» euro that never happened.

> **Rule 2: a row with a negative Quantity is a return. Returns stay in: units and revenue count after returns.**
>
> **Rule 3: an order is an invoice whose number does not start with C.**
"""),
    code('''
is_return_invoice = data["InvoiceNo"].str.startswith("C")
orders = data[~is_return_invoice]                   # ~ means "not": all rows that are not on a return invoice
print(orders["InvoiceNo"].nunique(), "orders")      # .nunique() counts different values
# CHECK: «data.orders» orders
'''),
    md("""
### 3.4 Missing customer numbers

Rows without a CustomerID are **guests**: people who bought without an account. Many tutorials delete such rows with `dropna()`. Here that would delete «data.guest_orders» real orders, «data.guest_orders_share» % of all orders.

> **Rule 4: rows without CustomerID stay in. Leave them out only for questions about customers.**

## 4. Transform: a new column
"""),
    code('''
data["Revenue"] = data["Quantity"] * data["UnitPrice"]      # for every row at once: no loop needed
print(f"Revenue 2025: {data['Revenue'].sum():,.2f} euro")
# CHECK: Revenue 2025: «revenue.net» euro
'''),
    md("""
A return has a negative quantity, so its revenue is negative too: the sum is the revenue **after returns**.

## 5. Analyse: group, sum, sort

Almost every business question follows one pattern: **group** the rows, **sum** (or count) a column, **sort** the result. First on five rows you can check in your head:
"""),
    code('''
tiny = pd.DataFrame({"Product": ["Tea", "Coffee", "Tea", "Coffee", "Tea"],
                     "Quantity": [2, 1, 3, 4, -1]})
print(tiny.groupby("Product")["Quantity"].sum())
# CHECK: Coffee 5 and Tea 4
'''),
    md("### 5.1 What sells best?"),
    code('''
units = data.groupby("Description")["Quantity"].sum().sort_values(ascending=False)
top10 = units.head(10)
print(top10)
# CHECK: «products.best.product» «products.best.units», then «products.second.product» «products.second.units»
'''),
    code('''
# visualise: a horizontal bar chart of the ten best sellers
top10.sort_values().plot.barh(color="#004B96", figsize=(8, 4))
plt.title("Top 10 products by units sold, 2025")
plt.xlabel("units, after returns")
plt.ylabel("")
plt.show()
'''),
    md("""
Coffee capsules lead **by units**, with **«products.best.units» units**. Remember this number: in part 3 it is the check for the AI's answer. "What sells best?" could also mean **by revenue**, and then another product wins (task A, at home). Neither answer is wrong: the owner has to say what "best" means, or you do and write it down.
"""),
    md("### 5.2 When do we sell?"),
    code('''
by_month = data.groupby("Month")["Revenue"].sum()
print(by_month.round(0))
print("Best month:", by_month.idxmax(), " revenue:", round(by_month.max(), 2))
# CHECK: Best month: «months.best.number»  revenue: «months.best.revenue»
'''),
    md("### 5.3 Where do we sell?"),
    code('''
countries = pd.DataFrame({
    "orders": orders.groupby("Country")["InvoiceNo"].nunique(),     # rule 3: invoices without a C
    "revenue": data.groupby("Country")["Revenue"].sum(),            # rule 2: after returns
})
countries["revenue_per_order"] = countries["revenue"] / countries["orders"]
print(countries.sort_values("orders", ascending=False).round(2))
# CHECK: «countries.most_orders.country» has the most orders («countries.most_orders.orders»), «countries.highest_per_order.country» the highest revenue per order («countries.highest_per_order.per_order»)
'''),
    md("""
Two different winners: most orders come from Austria, but an order from Switzerland is worth almost three times as much. Which country is "the best" depends on what you mean, so say what you mean.

## 6. Your turn

**Task C**. What if we had deleted the returns? The first line below makes a table `no_returns` with only the rows where `Quantity` is greater than 0. Which product sells best now, and which month is the best? Predict first, then copy the two calculations and run.

Tasks A and B are in the part **At home** at the end of this notebook.
"""),
    code('''
no_returns = data[data["Quantity"] > 0]      # the table without the returns
# Copy the line of 5.1 that makes units and the line of 5.2 that makes by_month below,
# change data to no_returns in both, then add print(units.head(1)) and print(by_month.idxmax()).
'''),
    code('''
#@title Our answer to task C (open after you tried)
no_returns = data[data["Quantity"] > 0]
best = no_returns.groupby("Description")["Quantity"].sum().sort_values(ascending=False)
print(best.head(1))
print("Best month:", no_returns.groupby("Month")["Revenue"].sum().idxmax())
# CHECK: «choices.1.best_product» «choices.1.best_units» and Best month: 11
''', form=True),
    md("""
One deleted kind of row, and both answers change: «choices.1.best_product» becomes the best seller, only because the cancelled order of «cancelled.quantity» packs still counts as a sale, and the best month moves from December to November. Remember this in notebook 3, when an AI cleans the data for you.
"""),
    md("""
## 7. Summary

| Step | What you did | pandas |
|---|---|---|
| Load | read the export from a link | `pd.read_csv` |
| Explore | looked at rows, types and extremes | `head`, `info`, `describe`, `value_counts` |
| Clean | removed repeats, made dates, decided on returns and guests | `drop_duplicates`, `pd.to_datetime`, `isna` |
| Transform | added month and revenue | `data["Revenue"] = ...` |
| Analyse | grouped, summed, sorted | `groupby`, `sum`, `nunique`, `sort_values` |
| Visualise | drew the product chart (the chart by month is in the part At home) | `.plot.barh`, `.plot.bar` |

The part **At home** below holds what we skipped in class: `info` and `describe`, the rows per country (`value_counts`), the returns and the guests counted, the chart by month, and tasks A and B.

**Our four rules**

1. Remove repeated rows first.
2. A row with a negative Quantity is a return. Returns stay in: units and revenue count after returns.
3. An order is an invoice whose number does not start with C.
4. Rows without CustomerID stay in. Leave them out only for questions about customers.

In notebook 3 an AI writes this kind of code for you. You now know what it has to get right.
"""),
]

NB2_HOME = [
    md("""
## More on section 2: explore the whole table

`info()` lists the columns, how many values each has, and their types. `describe()` gives the count, the mean, and the smallest and largest value of every number column. Both run on `raw`, the export as it came, because `data` is cleaned by now.
"""),
    code('''
raw.info()          # the columns, how many values each has, and their types
'''),
    code('''
raw.describe()      # count, mean, smallest and largest value of every number column
'''),
    md("""
### More moves with a DataFrame

The two moves of section 2 on the export as it came: count the values of one column, keep the rows of one country, and count the different products.
"""),
    code('''
print(raw["Country"].value_counts())                # one column, its values counted

austria = raw[raw["Country"] == "Austria"]          # only the rows where the condition is true
print(len(austria), "rows from Austria")
print(raw["Description"].nunique(), "different products")
# CHECK: «data.austria_rows_raw» rows from Austria and «data.products» different products
'''),
    md("""
## More on section 3: returns and guests in numbers

How many returns and how many rows without a customer number are left after rule 1:
"""),
    code('''
returns = data[data["Quantity"] < 0]
print(len(returns), "rows with a negative quantity")
returns.head()
# CHECK: «data.return_rows» rows with a negative quantity
'''),
    code('''
no_id = data[data["CustomerID"].isna()]             # .isna() is True where a value is missing
guest_orders = no_id[~no_id["InvoiceNo"].str.startswith("C")]["InvoiceNo"].nunique()
print(len(no_id), "rows without CustomerID (returns included);", guest_orders, "guest orders")
# CHECK: «data.no_customer_rows» rows without CustomerID (returns included); «data.guest_orders» guest orders
'''),
    md("""
## More on section 5: revenue by month as a chart
"""),
    code('''
by_month = data.groupby("Month")["Revenue"].sum()   # as in section 5.2, in case task C changed it
by_month.plot.bar(color="#004B96", figsize=(8, 3.5))
plt.title("Revenue by month, 2025")
plt.xlabel("month")
plt.ylabel("euro, after returns")
plt.show()
'''),
    md("""
## Tasks A and B

Copy a cell from above, change it, and compare with the `# CHECK` line in our answer.

**Task A**. Which product brings the most **revenue**? (Section 5.1 counts units.)
"""),
    code("# your code here\n"),
    code('''
#@title Our answer to task A (open after you tried)
revenue_by_product = data.groupby("Description")["Revenue"].sum().sort_values(ascending=False)
print(revenue_by_product.head(3).round(2))
# CHECK: «products.best_by_revenue.product» with «products.best_by_revenue.revenue» euro
''', form=True),
    md("**Task B**. Which month is the weakest, and what is its revenue?"),
    code("# your code here\n"),
    code('''
#@title Our answer to task B (open after you tried)
by_month = data.groupby("Month")["Revenue"].sum()
print("Weakest month:", by_month.idxmin(), " revenue:", round(by_month.min(), 2))
# CHECK: Weakest month: «months.worst.number»  revenue: «months.worst.revenue»
''', form=True),
    md("""
## If you have time

Which product comes back most often? Count the return rows per product.
"""),
    code("# your code here\n"),
    code('''
#@title Our answer (open after you tried)
print(data[data["Quantity"] < 0].groupby("Description").size().sort_values(ascending=False).head(3))
# CHECK: «products.most_return_lines.product» «products.most_return_lines.lines»
''', form=True),
]

# ============================================================================================ notebook 3
NB3 = [
    header(3, """
**Part 3 of the session.** In notebook 2 you analysed the shop by hand. Now an AI does the typing. Your job changes: you **say what you mean**, you **read** what comes back, and you **check** it against something you know.

Each section has a prompt to copy, an empty cell for the code your AI writes, and a closed cell with our answer and its `# CHECK` numbers.

In class you saw a coding agent answer these questions live; here you do it yourself with the AI you have. **Start with** sections 1 to 3 and *Your three checks*; sections 4 to 6 are in the last part, **At home**. With a coding agent such as GitHub Copilot, use the four rounds in the folder `agent_demo` of the course page instead.

This notebook starts fresh: its first cell loads the export again and applies our four rules, so you do not need notebook 2 open. The prompts ask the AI to leave the tables `raw`, `data` and `orders` unchanged. If its code changes them by mistake, nothing is lost: the line `raw, data, orders = fresh_tables()` at the top of the prepared cells builds them again from the untouched export. Keep that line.
"""),
    code('''
# Start here: run this cell first. It loads the export and applies our rules from notebook 2.
from pathlib import Path
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt

''' + LOAD + '''

EXPORT = pd.read_csv(FILE)                                  # the export; nothing in this notebook changes it


def fresh_tables():
    """The three tables of this notebook, built again from the untouched export."""
    raw = EXPORT.copy()                                         # the export as it came
    data = raw.drop_duplicates().copy()                         # rule 1: repeated rows out
    data["InvoiceDate"] = pd.to_datetime(data["InvoiceDate"])
    data["Month"] = data["InvoiceDate"].dt.month
    data["Revenue"] = data["Quantity"] * data["UnitPrice"]      # rule 2: returns stay in, with negative revenue
    orders = data[~data["InvoiceNo"].str.startswith("C")]       # rule 3: an order is an invoice without a C
    return raw, data, orders


raw, data, orders = fresh_tables()
print(f"Ready: raw has {len(raw):,} rows, data has {len(data):,} rows and {orders['InvoiceNo'].nunique():,} orders")
# CHECK: Ready: raw has «data.rows_raw» rows, data has «data.rows» rows and «data.orders» orders
'''),
    md(f"""
### Which AI?

- **Gemini in Colab.** Add an empty code cell with **+ Code**, click **generate** in its grey line *Start coding or generate with AI*, type the prompt, and the code appears in that cell. Then copy the code into the prepared cell, below its first line, and run it there. The Gemini icon at the bottom of the notebook opens a chat that can see your notebook. You need a personal Google account and must be 18 or older; there is a daily limit.
- **Any chat AI in another tab** (ChatGPT, Claude, Gemini, Copilot). It cannot see your notebook, so paste the context below first, then the prompt. Copy the code it gives you into the empty cell and run it here.

> **Context for a chat AI:** *"{CONTEXT}"*

**Course data only.** What you type into an AI tool leaves your computer; at some providers people may review it. Never paste real company data, personal data or passwords into a tool your organisation has not cleared.
"""),
    md(f"""
## 1. The quick question

**Ask your AI** exactly this, nothing more:

{quote(QUICK)}

Run its code in the cell below.
"""),
    code("raw, data, orders = fresh_tables()      # keep this line: it starts again from the untouched export\n# paste the AI's code here\n"),
    md("""
**Your answer** (double-click, write, Shift + Enter):

- Product and units:
- Best month:
- What did the AI do with negative quantities, repeated rows and missing customer numbers? Did it tell you?

Then run the closed cell below: it answers the same question in four ways.
"""),
    code('''
#@title Our answer: one question, four answers (open after you tried)
raw, data, orders = fresh_tables()


def answer(table):
    """Best product by units, and best month by revenue, for one version of the table."""
    units = table.groupby("Description")["Quantity"].sum().sort_values(ascending=False)
    revenue = (table["Quantity"] * table["UnitPrice"]).groupby(pd.to_datetime(table["InvoiceDate"]).dt.month).sum()
    return {"best product": units.index[0], "units": int(units.iloc[0]), "best month": int(revenue.idxmax()),
            "revenue 2025": round(float((table["Quantity"] * table["UnitPrice"]).sum()), 2)}

no_repeats = raw.drop_duplicates()
four = pd.DataFrame({
    "nothing cleaned: sum everything": answer(raw),
    "repeats removed, then returns deleted": answer(no_repeats[no_repeats["Quantity"] > 0]),
    "repeats removed, then guests deleted": answer(no_repeats[no_repeats["CustomerID"].notna()]),
    "our rules": answer(no_repeats),
}).T
print(four.to_string())
# CHECK: «choices.0.best_units», «choices.1.best_product» «choices.1.best_units», «choices.2.best_units», «choices.3.best_product» «choices.3.best_units»
# CHECK: revenue «choices.0.revenue», «choices.1.revenue», «choices.2.revenue», «choices.3.revenue»
''', form=True),
    md("""
Four reasonable-looking ways to clean give four revenue totals. One of them makes «choices.1.best_product» the best seller, only because the cancelled order of «cancelled.quantity» packs still counts as a sale, and it moves the best month to November. Your AI chose one of these ways for you, or a mix of them (then its numbers differ again).

The table also made a choice of its own: it compares products by **units** and months by **revenue**. Your AI may have measured differently. By revenue, for example, the best product is «products.best_by_revenue.product». The answer is only as good as the choices behind it, so make the choices yours.
"""),
    md(f"""
## 2. The same question, with our rules

**Ask your AI:**

{quote(PRECISE)}
"""),
    code("raw, data, orders = fresh_tables()      # keep this line: it starts again from the untouched export\n# paste the AI's code here\n"),
    code('''
#@title Our answer with our rules (open after you tried)
raw, data, orders = fresh_tables()
units = data.groupby("Description")["Quantity"].sum().sort_values(ascending=False)
by_month = data.groupby("Month")["Revenue"].sum()
print("Most units:", units.index[0], int(units.iloc[0]))
print("Best month:", by_month.idxmax(), round(by_month.max(), 2))
# CHECK: Most units: «products.best.product» «products.best.units»
# CHECK: Best month: «months.best.number» «months.best.revenue»
''', form=True),
    md("""
A good prompt has four parts: **the data** (which table, which columns), **the rules** (what counts and what does not), **the task**, and **the output** you want to see. With the rules in the prompt, every AI should give the numbers of the `# CHECK` lines.

## 3. Find the wrong line

An AI wrote the next cell for the question *"What is the average order value per country?"* It runs without an error and the result looks reasonable. Run it.
"""),
    code('''
raw, data, orders = fresh_tables()      # start again from the untouched export

# Written by an AI
average_order_value = data.groupby("Country")["Revenue"].mean().sort_values(ascending=False)
print(average_order_value.round(2))
'''),
    md("""
Is it right? Do not argue with the big table: **test the code on a tiny table you can work out by hand.**

The table below has two orders. Order 1 has three lines (10 + 20 + 30 = 60 euro), order 2 has one line (40 euro). The average order value is (60 + 40) / 2 = **50 euro**.
"""),
    code('''
tiny = pd.DataFrame({"InvoiceNo": ["1", "1", "1", "2"],
                     "Country": ["Austria", "Austria", "Austria", "Austria"],
                     "Revenue": [10.0, 20.0, 30.0, 40.0]})
print("The AI's line says:", tiny.groupby("Country")["Revenue"].mean().iloc[0])
print("By hand:", (60 + 40) / 2)
# CHECK: The AI's line says: «bug.tiny.mean_of_lines» and By hand: «bug.tiny.mean_order_value»
'''),
    md(f"""
The line averages **rows**, not **orders**: an order with three products counts three times. On the real data every number is far too small (it says «bug.wrong_top» euro for «bug.country», the right value is «bug.right_top»), the ranking of the countries even looks plausible, and nothing warned you.

**Your turn.** Repair it yourself, or paste the AI's cell into your AI and tell it what is wrong:

{quote(REPAIR)}
"""),
    code("raw, data, orders = fresh_tables()      # keep this line: it starts again from the untouched export\n# your code, or the AI's repaired code, here\n"),
    code('''
#@title Our answer (open after you tried)
raw, data, orders = fresh_tables()
revenue = data.groupby("Country")["Revenue"].sum()
n_orders = orders.groupby("Country")["InvoiceNo"].nunique()
print((revenue / n_orders).sort_values(ascending=False).round(2))
# CHECK: «bug.country» «bug.right_top»
''', form=True),
    md("""
## Your three checks

Before you trust code an AI wrote:

1. **Read it.** Which rows did it delete, which did it keep? Ask it to explain every line you cannot read.
2. **Test it small.** Run it on a tiny table that you can work out by hand.
3. **Compare it with something you know.** A total from another system, a number from last year, the result of a second method.

**Your answer:** which of the three would have caught the mistake in section 3? And which would have shown the choices your AI made silently in section 1?
"""),
]

NB3_HOME = [
    md("""
## 4. Beyond what you can write yet: customer groups

An AI can also write code you could not write yourself yet. That is its biggest gift and its biggest risk: you still have to judge the result.

The owner asks: *"Do we have different kinds of customers?"* A method for this is **k-means clustering**: it sorts rows into k groups so that the members of a group are similar. It works in three steps: (1) put k centres at random; (2) every customer joins the nearest centre; (3) every centre moves to the middle of its group. Steps 2 and 3 repeat until no customer changes its group. Nobody tells it the groups: that is what *unsupervised* means.

First we build a table with one row per customer. This is a question about customers, so rule 4 applies: we leave the guests out.
"""),
    code('''
def customer_table():
    """One row per customer with an account: number of orders, revenue, and revenue per order."""
    raw, data, orders = fresh_tables()
    known = data[data["CustomerID"].notna()]                # rule 4: only rows with a customer number
    table = pd.DataFrame({
        "orders": known[~known["InvoiceNo"].str.startswith("C")].groupby("CustomerID")["InvoiceNo"].nunique(),
        "revenue": known.groupby("CustomerID")["Revenue"].sum(),
    })
    table["value_per_order"] = table["revenue"] / table["orders"]
    return table


customers = customer_table()
print(len(customers), "customers")
customers.head()
# CHECK: «customers.n» customers
'''),
    md(f"""
**Ask your AI:**

{quote(KMEANS)}
"""),
    code("customers = customer_table()      # keep this line: it starts again from the untouched customer table\n# paste the AI's code here\n"),
    md("""
**Check it.** The next cell compares the column `customers["group"]` your AI made with our result. Run it after the AI's code.
"""),
    code('''
#@title Check my groups (run after the AI's code)
from scipy.optimize import linear_sum_assignment
from sklearn.cluster import KMeans
from sklearn.metrics import adjusted_rand_score
from sklearn.preprocessing import StandardScaler

reference = customer_table()                                # our own untouched copy of the customer table
two = reference[["orders", "value_per_order"]]
ours = KMeans(n_clusters=4, n_init=10, random_state=0).fit_predict(StandardScaler().fit_transform(two))
not_scaled = KMeans(n_clusters=4, n_init=10, random_state=0).fit_predict(two)

if "group" not in customers.columns:
    print('No column customers["group"] yet: run the AI\\'s code first, or open our answer below.')
elif customers["group"].reindex(reference.index).isna().any():
    print('customers["group"] has no value for some customers. Run the cell above again from its first line.')
else:
    yours = customers["group"].reindex(reference.index).to_numpy()      # matched by customer number
    sizes = sorted(pd.Series(yours).value_counts().tolist(), reverse=True)
    print("Your group sizes:", sizes)
    if len(sizes) != 4:
        print(f"NO MATCH: you have {len(sizes)} groups, not 4.")
    else:
        counts = pd.crosstab(ours, yours).to_numpy()
        rows, cols = linear_sum_assignment(-counts)             # match your group numbers to ours, one to one
        moved = len(reference) - counts[rows, cols].sum()       # customers that sit in another group
        if moved == 0:
            print("MATCH: exactly the same four groups as in our answer.")
        elif adjusted_rand_score(ours, yours) > 0.9:
            print(f"ALMOST: {moved} of {len(reference)} customers sit in another group than in our answer.")
            print("A different scaler or setting can do that. Compare your code with our answer.")
        elif adjusted_rand_score(not_scaled, yours) > 0.9:
            print("NO MATCH: this looks like k-means WITHOUT scaling. Is there a StandardScaler line, and is its result used?")
        else:
            print("NO MATCH: different groups. Check the two columns, the number of groups and the scaling.")
print("Our group sizes: ", sorted(np.bincount(ours).tolist(), reverse=True))
# CHECK: Our group sizes: «customers.sizes_scaled»
''', form=True),
    code('''
#@title Our answer: four kinds of customers (open after you tried)
raw, data, orders = fresh_tables()
shop = reference.copy()                                     # the untouched customer table of the check cell
shop["our_group"] = ours

# k-means only gives group numbers. We name each group from its centre: few or many orders, small or large orders.
centre = shop.groupby("our_group")[["orders", "value_per_order"]].mean()
many = centre["orders"] > centre["orders"].mean()
large = centre["value_per_order"] > centre["value_per_order"].mean()
names = {(False, False): "Occasional buyers", (True, False): "Regulars",
         (False, True): "Gift buyers", (True, True): "Business customers"}
shop["kind"] = shop["our_group"].map({g: names[(bool(many[g]), bool(large[g]))] for g in centre.index})

summary = shop.groupby("kind").agg(customers=("orders", "size"), orders=("orders", "mean"),
                                        value_per_order=("value_per_order", "mean"), revenue=("revenue", "sum"))
summary["revenue_share_%"] = 100 * summary["revenue"] / data["Revenue"].sum()
print(summary.sort_values("customers", ascending=False).round(1).to_string())

colour = {"Occasional buyers": "#0B5CAD", "Regulars": "#1B9E5A", "Gift buyers": "#E66A1F", "Business customers": "#D04F95"}
fig, axes = plt.subplots(1, 2, figsize=(11, 4), sharex=True, sharey=True)
for kind, part in shop.groupby("kind"):
    axes[0].scatter(part["orders"], part["value_per_order"], color=colour[kind], s=12, label=kind)
axes[0].legend(frameon=False, fontsize=9)
axes[0].set_title("With scaling: four kinds of customers")
axes[1].scatter(shop["orders"], shop["value_per_order"], c=np.array(list(colour.values()))[not_scaled], s=12)
axes[1].set_title("Without scaling: only bands of order value")
for ax in axes:
    ax.set_xlabel("orders in 2025")
axes[0].set_ylabel("revenue per order (euro)")
plt.tight_layout()
plt.show()
# CHECK: «customers.segments.3.customers» customers bring «customers.segments.3.revenue_share» % of the revenue
''', form=True),
    md("""
**Read the picture.** k-means only returns group numbers; the names are ours, read from the centres. Few orders and small orders: occasional buyers. Many small orders: regulars. Few large orders: gift buyers. Many large orders: business customers such as cafés and offices. The smallest group brings more than half of the revenue: that is worth knowing.

**Why the scaling sentence matters.** k-means measures distances. `orders` runs from «customers.orders_min» to «customers.orders_max», `value_per_order` from about «customers.value_min_eur» to «customers.value_max_eur» euro, so without scaling a difference of 25 orders counts as little as a difference of 25 euro, and the groups become mere bands of order value: a regular with 12 orders a year lands in the same group as a one-time buyer. Scaling puts both columns on the same footing. An AI will not always do it unasked, and the code runs either way.
"""),
    md(f"""
## 5. K-means in another world

The same method can reduce a picture to a few colours: it finds the 8 colours that represent all pixels best. This is the idea behind one kind of picture compression: a file that stores 8 colours instead of thousands can be much smaller. Our code only changes the colours; it does not save a file. Here you can check the result **with your eyes**, which is why this kind of task suits "vibe coding" so well.

**Ask your AI:**

{quote(PICTURE)}
"""),
    code("# paste the AI's code here\n"),
    code('''
#@title Our answer: a picture in 8 colours (open after you tried)
from sklearn.cluster import KMeans
from sklearn.datasets import load_sample_image

picture = load_sample_image("flower.jpg") / 255.0           # height x width x 3 colour values between 0 and 1
pixels = picture.reshape(-1, 3)                             # one row per pixel: red, green, blue
sample = pixels[np.random.default_rng(0).choice(len(pixels), 2000, replace=False)]
kmeans = KMeans(n_clusters=8, n_init=4, random_state=0).fit(sample)
small = kmeans.cluster_centers_[kmeans.predict(pixels)].reshape(picture.shape)

fig, axes = plt.subplots(1, 2, figsize=(10, 3.6))
axes[0].imshow(picture); axes[0].set_title(f"Original: {len(np.unique(pixels, axis=0)):,} colours")
axes[1].imshow(small); axes[1].set_title(f"k-means: {len(np.unique(small.reshape(-1, 3), axis=0))} colours")
for ax in axes:
    ax.axis("off")
plt.show()
print("colours after k-means:", len(np.unique(small.reshape(-1, 3), axis=0)))
# CHECK: colours after k-means: 8
''', form=True),
    md("""
## 6. Let the AI teach you

The best use of an AI while you learn is not "write it for me" but "explain it to me". Pick one line from this notebook that you do not fully understand, for example:

```
orders.groupby("Country")["InvoiceNo"].nunique()
```

**Ask your AI:** *"Explain this line to a beginner, part by part, with a tiny example table."* In Colab you can also select a cell and choose **Explain code**.

**Your answer:** the line in your own words.
"""),
]


def build(n, cells, home_cells):
    """The class part runs straight through; everything for home follows after the heading of home(n),
    and its code cells (not the closed answers) start with # AT HOME."""
    name = NAMES[n]
    nb = nbformat.v4.new_notebook()
    nb.metadata = {"kernelspec": {"display_name": "Python 3", "language": "python", "name": "python3"},
                   "language_info": {"name": "python"},
                   "colab": {"name": name, "provenance": [], "toc_visible": True}}
    parts = [("class", c) for c in cells] + [("home", home(n))] + [("home", c) for c in home_cells]
    for part, cell in parts:
        src = fill(cell["src"])
        if part == "class" and ("(at home)" in src or src.startswith("# AT HOME")):
            raise SystemExit(f"{name}: at-home material in the class part; move it to the part At home: {src[:150]}")
        if part == "home" and cell["type"] == "code" and not cell.get("form"):
            src = "# AT HOME: " + src.lstrip("# ") if src.startswith("# your code here") else "# AT HOME\n" + src
        if "«" in src or "@RAW@" in src:
            raise SystemExit(f"unfilled placeholder in {name}: {src[:200]}")
        cell_id = f"cell-{len(nb.cells):02d}"          # fixed ids: a rebuild without changes gives the same file
        if cell["type"] == "markdown":
            nb.cells.append(nbformat.v4.new_markdown_cell(src, id=cell_id))
        else:
            new = nbformat.v4.new_code_cell(src, id=cell_id)
            if cell.get("form"):
                new.metadata["cellView"] = "form"
            nb.cells.append(new)
    nbformat.validate(nb)
    out = ROOT / "notebooks" / name
    out.parent.mkdir(exist_ok=True)
    text = nbformat.writes(nb)
    out.write_text(text if text.endswith("\n") else text + "\n", encoding="utf-8", newline="\n")   # LF on Windows too
    return len(nb.cells)


def main():
    for n, cells, home_cells in ((1, NB1, NB1_HOME), (2, NB2, NB2_HOME), (3, NB3, NB3_HOME)):
        count = build(n, cells, home_cells)
        print(f"notebooks/{NAMES[n]}: {count} cells, {len(home_cells) + 1} of them in the part At home")


if __name__ == "__main__":
    main()
