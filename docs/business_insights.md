# Executive Business Insights Report (`retail_customer_sales_dataset.csv`)

**Dataset Scope:** Cleaned Retail Customer Sales Dataset (`7,000` unique transactions, `1,576` customers, `25` products, `2023-01-01` to `2024-12-31`)
**Verified Totals:** `76,731,189.27` Sales | `51,603,306.61` Cost | `25,127,882.66` Profit (`32.75%` Margin) | `21,068` Units | `10,961.60` AOV | `12.57%` Return Rate (`880` returns) | `3.09/5.0` Avg Rating

> *Currency Note:* Monetary fields (`Sales`, `Cost`, `Profit`, `Unit_Price`, `Income`) are un-prefixed numbers in the raw CSV representing Indian retail transactions (`UPI`, Indian cities/states) and are presented consistently with `INR` / numeric scale throughout.

## 1. Regional Performance

| Region | Transactions | Customers | Sales | Sales Share | Profit | Margin % | Avg Rating | Return Rate |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| East | 1,765 | 386 | 20,018,192.35 | 26.09% | 6,607,664.00 | 33.01% | 3.10 | 11.95% |
| West | 1,798 | 409 | 19,758,995.56 | 25.75% | 6,472,920.07 | 32.76% | 3.08 | 12.79% |
| South | 1,761 | 397 | 18,890,109.55 | 24.62% | 6,177,763.05 | 32.70% | 3.12 | 12.27% |
| North | 1,676 | 384 | 18,063,891.81 | 23.54% | 5,869,535.54 | 32.49% | 3.08 | 13.31% |

## 2. Category & Top Product Performance

| Category | Transactions | Quantity | Sales | Sales Share | Profit | Margin % | Return Rate |
|---|---:|---:|---:|---:|---:|---:|---:|
| Electronics | 1,975 | 5,974 | 37,639,557.39 | 49.05% | 12,352,219.50 | 32.82% | 12.10% |
| Furniture | 979 | 2,961 | 26,057,893.88 | 33.96% | 8,547,604.77 | 32.80% | 13.18% |
| Clothing | 1,533 | 4,563 | 7,781,680.39 | 10.14% | 2,521,027.84 | 32.40% | 13.50% |
| Grocery | 1,669 | 5,087 | 2,685,875.10 | 3.50% | 874,840.19 | 32.57% | 12.46% |
| Office Supplies | 844 | 2,483 | 2,566,182.51 | 3.34% | 832,190.36 | 32.43% | 11.49% |

### Top 10 Products by Sales

| Rank | Product | Category | Transactions | Qty | Sales | Profit | Margin % |
|---:|---|---|---:|---:|---:|---:|---:|
| 1 | LED Monitor | Electronics | 402 | 1,204 | 7,859,851.28 | 2,594,430.07 | 33.01% |
| 2 | Wireless Mouse | Electronics | 399 | 1,223 | 7,742,278.92 | 2,495,279.31 | 32.23% |
| 3 | USB-C Hub | Electronics | 419 | 1,220 | 7,523,589.74 | 2,505,695.77 | 33.30% |
| 4 | Laptop Stand | Electronics | 384 | 1,154 | 7,347,640.69 | 2,404,988.08 | 32.73% |
| 5 | Bluetooth Speaker | Electronics | 371 | 1,173 | 7,166,196.76 | 2,351,826.27 | 32.82% |
| 6 | Filing Cabinet | Furniture | 207 | 650 | 5,880,199.69 | 1,887,417.49 | 32.10% |
| 7 | Study Table | Furniture | 196 | 567 | 5,493,977.41 | 1,820,756.36 | 33.14% |
| 8 | Bean Bag | Furniture | 212 | 612 | 5,479,646.08 | 1,825,083.14 | 33.31% |
| 9 | Office Chair | Furniture | 195 | 613 | 4,941,685.01 | 1,618,803.01 | 32.76% |
| 10 | Bookshelf | Furniture | 169 | 519 | 4,262,385.69 | 1,395,544.77 | 32.74% |

## 3. Payment Method, Delivery Mode & Satisfaction

### Payment Method Mix

| Payment Method | Transactions | Sales | Sales Share | Profit | Margin % | Return Rate |
|---|---:|---:|---:|---:|---:|---:|
| Cash on Delivery | 1,408 | 16,275,494.33 | 21.21% | 5,296,484.55 | 32.54% | 13.14% |
| UPI | 1,405 | 15,813,740.86 | 20.61% | 5,201,137.22 | 32.89% | 14.09% |
| Debit Card | 1,417 | 15,496,237.98 | 20.20% | 5,124,125.74 | 33.07% | 12.14% |
| Credit Card | 1,337 | 14,633,147.27 | 19.07% | 4,794,066.38 | 32.76% | 11.52% |
| Net Banking | 1,433 | 14,512,568.83 | 18.91% | 4,712,068.77 | 32.47% | 11.93% |

### Delivery Mode & Satisfaction

| Delivery Mode | Transactions | Sales | Profit | Avg Lead Days | Avg Rating | Return Rate |
|---|---:|---:|---:|---:|---:|---:|
| Standard | 4,249 | 46,995,718.32 | 15,327,551.05 | 5.65 | 3.08 | 12.61% |
| Express | 2,055 | 21,716,641.57 | 7,141,138.69 | 5.64 | 3.12 | 12.41% |
| Same-Day | 696 | 8,018,829.38 | 2,659,192.92 | 5.78 | 3.11 | 12.79% |

### Customer Satisfaction & Return Behavior

| Satisfaction Level | Transactions | Sales | Profit | Avg Rating | Return Rate |
|---|---:|---:|---:|---:|---:|
| High | 2,611 | 28,963,745.35 | 9,401,329.19 | 3.88 | 3.98% |
| Medium | 2,585 | 28,059,578.41 | 9,238,778.25 | 2.92 | 10.99% |
| Low | 1,804 | 19,707,865.51 | 6,487,775.22 | 2.22 | 27.27% |

## 4. Discount Band Impact

| Discount Band | Transactions | Gross Sales | Discount Given | Net Sales | Net Profit | Margin % |
|---|---:|---:|---:|---:|---:|---:|
| 1. Low (0-10%) | 1,668 | 23,308,452.50 | 1,481,893.06 | 21,826,559.44 | 7,190,240.61 | 32.94% |
| 2. Moderate (11-20%) | 2,329 | 31,727,079.18 | 4,846,592.91 | 26,880,486.27 | 8,781,322.45 | 32.67% |
| 3. Medium-High (21-30%) | 1,679 | 23,327,959.57 | 5,850,004.65 | 17,477,954.92 | 5,704,832.50 | 32.64% |
| 4. High (31-40%) | 855 | 10,939,577.15 | 3,802,292.06 | 7,137,285.09 | 2,348,331.67 | 32.90% |
| 5. Deep (>40%) | 469 | 6,340,924.17 | 2,932,020.62 | 3,408,903.55 | 1,103,155.43 | 32.36% |
