# Course data: the 2025 orders of an online shop

Synthetic data for the session "A Walk Through Python For Data Analysts". The shop **Dachs Kaffee & Tee** (Dachs is German for badger), its products and its customers are invented; any likeness to a real firm is coincidence. `make_dataset.py` makes the file with a fixed random seed, so running it again gives the identical file.

## Files

| File | Rows | One row is |
|---|---|---|
| `orders_2025.csv` | 19,204 | one order line of the export: one product on one invoice |
| `make_dataset.py` | | the generator (fixed seed) |

The export covers 2025-01-01 to 2025-12-31: 5,893 orders and 441 return invoices, 1,012 customers with an account, 36 products, 7 countries.

## `orders_2025.csv`

The eight columns are those of the well-known Online Retail data set, so what you learn here carries over.

| Column | Meaning |
|---|---|
| `InvoiceNo` | the invoice number; several rows share it when an order has several products. An invoice that starts with `C` is a return |
| `StockCode` | the product code |
| `Description` | the product name |
| `Quantity` | how many units; negative on a return |
| `InvoiceDate` | day and time of the invoice, as text: `2025-03-14 10:32` |
| `UnitPrice` | price of one unit in euro |
| `CustomerID` | the customer number; empty when a guest bought without an account |
| `Country` | where the customer lives |

## What is hidden in the export

The notebooks find three things, and each one leads to a rule.

| What | How much | Rule |
|---|---|---|
| **Repeated rows**: every row of 17 March and 18 March 2025 is in the file twice, because the export ran twice for these days | 118 rows | 1. Remove repeated rows first. |
| **Returns**: rows with a negative `Quantity` on an invoice that starts with `C`. One guest ordered 6,000 packs of Chocolate Beans 150 g on 2025-11-12 and cancelled the order on 2025-11-14 | 448 rows | 2. A row with a negative Quantity is a return. Returns stay in: units and revenue count after returns. 3. An order is an invoice whose number does not start with C. |
| **Guests**: rows without `CustomerID` | 1,267 rows (returns included); 521 guest orders | 4. Rows without CustomerID stay in. Leave them out only for questions about customers. |

After rule 1 the table has 19,086 rows. The counts of returns and guest rows above are taken after rule 1; in the raw file they are 452 and 1,277.

## Known results with the four rules

| Question | Answer |
|---|---|
| Revenue 2025, after returns | 547,067 euro (rounded) |
| Best-selling product by units | Coffee Capsules 20 pcs, 6,134 units |
| Product with the highest revenue | Espresso Beans 1 kg, 111,602 euro |
| Best month by revenue | December, 76,070 euro |
| Weakest month by revenue | August, 30,430 euro |
| Country with the most orders | Austria, 3,563 orders |
| Country with the highest revenue per order | Switzerland, 218.56 euro |
| Product that comes back most often | Glass Teapot 1 l, 72 return rows |

Four kinds of customers are in the data, and the export does not say who is which. k-means on the number of orders and the revenue per order, both scaled, finds them again (notebook 3):

| Group (the names are ours) | Customers | Orders, average | Revenue per order, average | Share of revenue |
|---|---|---|---|---|
| Occasional buyers | 622 | 1.8 | 42.5 euro | 8.7 % |
| Regulars | 240 | 12.1 | 44.7 euro | 23.7 % |
| Gift buyers | 108 | 1.9 | 205.5 euro | 7.8 % |
| Business customers | 42 | 27.6 | 265.0 euro | 56.0 % |
| Guests without an account | | | | 3.8 % |

Every number on this page is computed by `analysis/build_evidence.py` and stored in `evidence/results.json`.
