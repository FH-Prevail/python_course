# Course data: the 2025 orders of an online shop

Synthetic data for the session "A Walk Through Python For Data Analysts". The shop **Dachs Kaffee & Tee** (Dachs is German for badger), its products and its customers are invented; any likeness to a real firm is coincidence. `make_dataset.py` makes the file with a fixed random seed, so running it again gives the identical file.

## Files

| File | Rows | One row is |
|---|---|---|
| `orders_2025.csv` | «data.rows_raw» | one order line of the export: one product on one invoice |
| `make_dataset.py` | | the generator (fixed seed) |

The export covers «data.first_day» to «data.last_day»: «data.orders» orders and «data.return_invoices» return invoices, «data.customers» customers with an account, «data.products» products, «data.countries» countries.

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
| **Repeated rows**: every row of «REPEATED_DAYS» is in the file twice, because the export ran twice for these days | «data.repeated_rows» rows | 1. «RULE1» |
| **Returns**: rows with a negative `Quantity` on an invoice that starts with `C`. One guest ordered «cancelled.quantity» packs of «cancelled.product» on «cancelled.day» and cancelled the order on «cancelled.back_day» | «data.return_rows» rows | 2. «RULE2» 3. «RULE3» |
| **Guests**: rows without `CustomerID` | «data.no_customer_rows» rows (returns included); «data.guest_orders» guest orders | 4. «RULE4» |

After rule 1 the table has «data.rows» rows. The counts of returns and guest rows above are taken after rule 1; in the raw file they are «data.return_rows_raw» and «data.no_customer_rows_raw».

## Known results with the four rules

| Question | Answer |
|---|---|
| Revenue 2025, after returns | «revenue.net_eur» euro (rounded) |
| Best-selling product by units | «products.best.product», «products.best.units» units |
| Product with the highest revenue | «products.best_by_revenue.product», «products.best_by_revenue.revenue_eur» euro |
| Best month by revenue | «months.best.month», «months.best.revenue_eur» euro |
| Weakest month by revenue | «months.worst.month», «months.worst.revenue_eur» euro |
| Country with the most orders | «countries.most_orders.country», «countries.most_orders.orders» orders |
| Country with the highest revenue per order | «countries.highest_per_order.country», «countries.highest_per_order.per_order» euro |
| Product that comes back most often | «products.most_return_lines.product», «products.most_return_lines.lines» return rows |

Four kinds of customers are in the data, and the export does not say who is which. k-means on the number of orders and the revenue per order, both scaled, finds them again (notebook 3):

«SEGMENT_TABLE»

Every number on this page is computed by `analysis/build_evidence.py` and stored in `evidence/results.json`.
