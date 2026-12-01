"""Run the three notebooks like Colab and check every # CHECK line.

    python3 scripts/verify_notebooks.py           # local files (works before anything is published)
    python3 scripts/verify_notebooks.py --github  # the published files on GitHub

Each notebook runs in a fresh temporary folder, as in a new Colab session. Without --github,
a small local web server serves this folder and stands in for raw.githubusercontent.com, so
the notebooks run unchanged.

Each notebook is also run along its in-class route alone (everything before its last part "At home",
without the closed answer cells), to show that the 90-minute route works without the rest.

A CHECK line passes when every number in it appears in the cell's output with the same sign
and the exact value, or, for a line without numbers, when its text appears there. A cell that raises an error or prints a
warning fails. The notebooks stay saved without outputs.

Notebook 3 is also run seven more times the way students will use it: with correct k-means
code pasted in, twice with different settings (the check cell must say MATCH), with one customer
moved to another group (ALMOST), with five groups (NO MATCH), with AI code that damages raw, data and orders and scales the
customer table in place (every CHECK line must still hold), with k-means without scaling
(NO MATCH, pointing to the scaling), and with the wrong line of section 3 repaired.

Ends with ALL NOTEBOOK CHECKS PASSED.
"""

from __future__ import annotations

import argparse
from decimal import Decimal
import functools
import http.server
import re
import socketserver
import tempfile
import threading
from pathlib import Path

import nbformat
from nbclient import NotebookClient

ROOT = Path(__file__).resolve().parents[1]
RAW = "https://raw.githubusercontent.com/FH-Prevail/python_course/main"
NOTEBOOKS = ["1_python_basics.ipynb", "2_analyse_the_shop.ipynb", "3_ai_writes_the_code.ipynb"]

PASTE_SCALED = '''
from sklearn.cluster import KMeans
from sklearn.preprocessing import StandardScaler
X = StandardScaler().fit_transform(customers[["orders", "value_per_order"]])
customers["group"] = KMeans(n_clusters=4, random_state=0).fit_predict(X)
print(customers.groupby("group").agg(n=("orders", "size"), orders=("orders", "mean"), value=("value_per_order", "mean")))
'''
PASTE_ALMOST = PASTE_SCALED + '''
first = customers.index[0]
customers.loc[first, "group"] = (customers.loc[first, "group"] + 1) % 4      # one customer in another group
'''
PASTE_INPLACE = '''
from sklearn.cluster import KMeans
from sklearn.preprocessing import StandardScaler
customers[["orders", "value_per_order"]] = StandardScaler().fit_transform(customers[["orders", "value_per_order"]])
customers["group"] = KMeans(n_clusters=4, random_state=0).fit_predict(customers[["orders", "value_per_order"]])
customers = customers.sort_values("value_per_order")
'''
SPOIL = '''
raw.drop_duplicates(inplace=True)
raw = raw[raw["Quantity"] > 0]
data = data.dropna(subset=["CustomerID"])
data["Revenue"] = data["Revenue"].abs()
orders = orders.head(10)
'''
PASTE_FIVE = PASTE_SCALED.replace("n_clusters=4", "n_clusters=5")
PASTE_UNSCALED = '''
from sklearn.cluster import KMeans
customers["group"] = KMeans(n_clusters=4, n_init=10, random_state=0).fit_predict(customers[["orders", "value_per_order"]])
'''
PASTE_MINMAX = '''
from sklearn.cluster import KMeans
from sklearn.preprocessing import MinMaxScaler
X = MinMaxScaler().fit_transform(customers[["orders", "value_per_order"]])
customers["group"] = KMeans(n_clusters=4, n_init="auto", random_state=42).fit_predict(X) + 1
'''


def serve():
    """Serve the course folder; it stands in for raw.githubusercontent.com."""

    class Handler(http.server.SimpleHTTPRequestHandler):
        def log_message(self, *args):
            pass

    httpd = socketserver.TCPServer(("127.0.0.1", 0), functools.partial(Handler, directory=str(ROOT)))
    threading.Thread(target=httpd.serve_forever, daemon=True).start()
    return httpd, f"http://127.0.0.1:{httpd.server_address[1]}"


def numbers(text: str) -> list[str]:
    """Every number in the text, by exact value: 17,700.0 and 17700 are the same, so are 3.4 and 3.40.
    A minus sign counts when it starts the number (-29.9), not when it joins two numbers (2025-11-12)."""
    found = []
    for sign, digits in re.findall(r"(?<![\w.])(-?)(\d[\d,]*(?:\.\d+)?)", text):
        value = Decimal(digits.replace(",", "").rstrip(".")).normalize()
        found.append(str(-value if sign else value) if value != 0 else "0")
    return found


def output_text(cell) -> str:
    parts, last_stream = [], None
    for out in cell.get("outputs", []):
        if out.get("output_type") == "stream":
            if out.get("name") == last_stream:          # one print can arrive in pieces (seen on Windows):
                parts[-1] += out.get("text", "")        # join them as Jupyter shows them
            else:
                parts.append(out.get("text", ""))
            last_stream = out.get("name")
            continue
        last_stream = None
        if out.get("output_type") in ("execute_result", "display_data"):
            parts.append(out.get("data", {}).get("text/plain", ""))
        elif out.get("output_type") == "error":
            parts.append("\n".join(out.get("traceback", [])))
    return "\n".join(parts)


def check_cell(cell) -> list[str]:
    problems = []
    out = output_text(cell)
    out_numbers = set(numbers(out))
    flat = " ".join(out.split())
    for line in cell.source.splitlines():
        if "# CHECK:" not in line:
            continue
        want = line.split("# CHECK:", 1)[1].strip()
        need = numbers(want)
        if need:
            missing = [n for n in need if n not in out_numbers]
            if missing:
                problems.append(f"CHECK '{want}': not in output: {missing}")
        elif " ".join(want.split()) not in flat:
            problems.append(f"CHECK '{want}': text not in output")
    return problems


def execute(nb, base):
    for cell in nb.cells:
        if cell.cell_type == "code":
            cell.source = cell.source.replace(RAW, base)
    with tempfile.TemporaryDirectory() as tmp:
        NotebookClient(nb, timeout=600, kernel_name="python3", resources={"metadata": {"path": tmp}},
                       allow_errors=True).execute()
    return nb


def faults(nb) -> list[str]:
    """Errors, warnings and failed CHECK lines of an executed notebook."""
    problems = []
    for i, cell in enumerate(nb.cells):
        if cell.cell_type != "code":
            continue
        for out in cell.get("outputs", []):
            if out.get("output_type") == "error":
                problems.append(f"cell {i}: {out.get('ename')}: {str(out.get('evalue'))[:300]}")
            if out.get("output_type") == "stream" and out.get("name") == "stderr":
                problems.append(f"cell {i}: warning or stderr output: {out.get('text', '')[:300]}")
        problems += [f"cell {i}: {p}" for p in check_cell(cell)]
    return problems


def run(name: str, base: str) -> list[str]:
    nb = execute(nbformat.read(ROOT / "notebooks" / name, as_version=4), base)
    problems = faults(nb)
    code_cells = sum(c.cell_type == "code" for c in nb.cells)
    checks = sum(c.source.count("# CHECK:") for c in nb.cells if c.cell_type == "code")
    if not problems:
        print(f"   {code_cells} code cells ran, {checks} CHECK lines hold")
    return problems


def run_pasted(base: str, pasted: str, expect: str, label: str, checks: bool = False, spoil: bool = False) -> list[str]:
    """Notebook 3 with code in the k-means paste cell: the check cell must print `expect`.
    checks: every CHECK line of the notebook must hold as well. spoil: the paste cells of sections 1 and 2
    get code that damages raw, data and orders, as a careless AI answer might."""
    nb = nbformat.read(ROOT / "notebooks" / "3_ai_writes_the_code.ipynb", as_version=4)
    marker = [i for i, c in enumerate(nb.cells) if c.cell_type == "code" and c.source.startswith("#@title Check my groups")]
    if len(marker) != 1:
        return ["the check cell of notebook 3 was not found"]
    paste = nb.cells[marker[0] - 2]
    if "# paste the AI's code here" not in paste.source:
        return ["the paste cell before the check cell was not found"]
    paste.source = paste.source + pasted
    if spoil:
        spots = [c for c in nb.cells[:marker[0] - 2] if c.cell_type == "code" and "# paste the AI's code here" in c.source]
        if len(spots) != 2:
            return ["the two paste cells of sections 1 and 2 were not found"]
        for c in spots:
            c.source = c.source + SPOIL
    nb = execute(nb, base)
    problems = [p for p in faults(nb) if checks or "CHECK" not in p]
    text = output_text(nb.cells[marker[0]])
    if expect not in text:
        problems.append(f"{label}: the check cell should say '{expect}' but printed: {text[:300]}")
    return problems


def run_repair(base: str) -> list[str]:
    """Notebook 3, section 3: a student's repair of the wrong line must give our number."""
    nb = nbformat.read(ROOT / "notebooks" / "3_ai_writes_the_code.ipynb", as_version=4)
    spot = [i for i, c in enumerate(nb.cells) if c.cell_type == "code" and "# your code, or the AI's repaired code" in c.source]
    if len(spot) != 1 or not nb.cells[spot[0]].source.startswith("raw, data, orders = fresh_tables()"):
        return ["the repair cell of notebook 3, with its reset line, was not found"]
    # a first, failed attempt damages data in the cell before; the repair cell must still start from fresh tables
    nb.cells.insert(spot[0], nbformat.v4.new_code_cell('data = data[data["Quantity"] > 0]      # a failed attempt'))
    spot[0] += 1
    nb.cells[spot[0]].source = nb.cells[spot[0]].source.split("\n")[0] + "\n" + ('order_value = data.groupby(["Country", "InvoiceNo"])["Revenue"].sum().reset_index()\n'
                                'order_value = order_value[~order_value["InvoiceNo"].str.startswith("C")]\n'
                                'fixed = data.groupby("Country")["Revenue"].sum() / order_value.groupby("Country")["InvoiceNo"].nunique()\n'
                                'print("REPAIRED", fixed.sort_values(ascending=False).round(2).iloc[0])')
    nb = execute(nb, base)
    problems = [p for p in faults(nb) if "CHECK" not in p]
    ours = output_text(nb.cells[spot[0] + 1])
    mine = output_text(nb.cells[spot[0]])
    top = re.search(r"REPAIRED ([\d.]+)", mine)
    if not top or f"{float(top.group(1)):g}" not in set(numbers(ours)):
        problems.append(f"a repaired cell does not give our number: {mine[:200]} against {ours[:200]}")
    return problems


def run_route(name: str, base: str) -> list[str]:
    """Only the in-class route of a notebook: everything before its last part "At home", without the closed
    answer cells. No # AT HOME cell may come before that part. Every remaining cell must run, and every CHECK
    line in it must hold."""
    nb = nbformat.read(ROOT / "notebooks" / name, as_version=4)
    start = [i for i, c in enumerate(nb.cells) if c.cell_type == "markdown" and c.source.startswith("# At home")]
    if len(start) != 1:
        return [f"expected one heading '# At home', found {len(start)}"]
    early = [i for i, c in enumerate(nb.cells[:start[0]]) if c.cell_type == "code" and c.source.startswith("# AT HOME")]
    if early:
        return [f"cells marked # AT HOME before the part At home: {early}"]
    keep = [c for c in nb.cells[:start[0]] if not (c.cell_type == "code" and c.metadata.get("cellView") == "form")]
    dropped = len(nb.cells) - len(keep)
    nb.cells = keep
    nb = execute(nb, base)
    problems = faults(nb)
    if not problems:
        ran = sum(c.cell_type == "code" for c in nb.cells)
        print(f"   in-class route: {ran} code cells ran, {dropped} cells left out")
    return problems


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--github", action="store_true")
    args = ap.parse_args()
    httpd, base = (None, RAW) if args.github else serve()
    failed = 0

    def report(label, problems):
        nonlocal failed
        print(("OK   " if not problems else "FAIL ") + label)
        for p in problems:
            print("   ", p)
        failed += bool(problems)

    try:
        for name in NOTEBOOKS:
            report(name, run(name, base))
        for name in NOTEBOOKS:
            report(f"{name}, only the in-class route", run_route(name, base))
        report("3_ai_writes_the_code.ipynb with k-means code pasted in (scaled)",
               run_pasted(base, PASTE_SCALED, "MATCH: exactly the same four groups", "scaled"))
        report("3_ai_writes_the_code.ipynb with another scaler, other settings and groups numbered from 1",
               run_pasted(base, PASTE_MINMAX, "MATCH: exactly the same four groups", "min-max"))
        report("3_ai_writes_the_code.ipynb with one customer moved to another group",
               run_pasted(base, PASTE_ALMOST, "ALMOST: 1 of", "almost"))
        report("3_ai_writes_the_code.ipynb with five groups instead of four",
               run_pasted(base, PASTE_FIVE, "NO MATCH: you have 5 groups, not 4.", "five groups"))
        report("3_ai_writes_the_code.ipynb with AI code that damages the tables and scales the customer table in place",
               run_pasted(base, PASTE_INPLACE, "MATCH: exactly the same four groups", "in place", checks=True, spoil=True))
        report("3_ai_writes_the_code.ipynb with k-means without scaling",
               run_pasted(base, PASTE_UNSCALED, "NO MATCH: this looks like k-means WITHOUT scaling", "unscaled"))
        report("3_ai_writes_the_code.ipynb with the wrong line repaired", run_repair(base))
    finally:
        if httpd:
            httpd.shutdown()
    if failed:
        raise SystemExit(f"{failed} RUN(S) FAILED")
    print("ALL NOTEBOOK CHECKS PASSED")


if __name__ == "__main__":
    main()
