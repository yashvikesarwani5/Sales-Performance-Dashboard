# Executive Business Insights Report

**Dataset Scope:** Cleaned Sample Superstore (`9,993` order lines, `5,009` distinct orders, `2014-01-03` to `2017-12-30`)  
**Control Totals:** `$2,296,919.49` Total Sales | `$286,409.08` Total Profit (`12.47%` Margin) | `37,871` Units Sold | `$458.56` Average Order Value

---

## 1. Regional Performance

| Region | Orders | Sales ($) | Sales Share | Profit ($) | Profit Share | Profit Margin |
|---|---:|---:|---:|---:|---:|---:|
| **West** *(Best)* | 1,611 | 725,457.82 | 31.58% | 108,418.45 | 37.85% | **14.94%** |
| **East** | 1,401 | 678,499.87 | 29.54% | 91,534.84 | 31.96% | 13.49% |
| **Central** | 1,175 | 501,239.89 | 21.82% | 39,706.36 | 13.86% | **7.92%** |
| **South** | 822 | 391,721.90 | 17.05% | 46,749.43 | 16.32% | 11.93% |

- **Best-Performing Region:** **West** leads in both revenue (`$725,457.82`, `31.58%` share) and profitability (`$108,418.45`, `37.85%` of total company profit at a `14.94%` margin). Together, **West + East** generate **`69.81%`** of total profit (`$199,953.29`).
- **State Outliers:**
  - **Top Profitable States:** California (`$457,687.63` sales, `$76,381.39` profit, `16.69%` margin), New York (`$310,876.27` sales, `$74,038.55` profit, `23.82%` margin), and Washington (`$138,641.27` sales, `$33,402.65` profit, `24.09%` margin).
  - **Worst Loss-Making States:** Texas (`-$25,729.36` loss, `-15.12%` margin), Ohio (`-$16,959.32` loss, `-21.75%` margin), Pennsylvania (`-$15,559.96` loss, `-13.35%` margin), Illinois (`-$12,607.89` loss, `-15.73%` margin), and North Carolina (`-$7,490.91` loss, `-13.47%` margin).

---

## 2. Category & Sub-Category Performance

| Category | Orders | Quantity | Sales ($) | Sales Share | Profit ($) | Profit Margin |
|---|---:|---:|---:|---:|---:|---:|
| **Technology** *(Best)* | 1,544 | 6,939 | 836,154.03 | 36.40% | 145,454.95 | **17.40%** |
| **Office Supplies** | 3,742 | 22,906 | 719,047.03 | 31.30% | 122,490.80 | 17.04% |
| **Furniture** *(Margin Drag)* | 1,764 | 8,026 | 741,718.42 | 32.29% | 18,463.33 | **2.49%** |

- **Best-Performing Category:** **Technology** leads both revenue (`$836,154.03`) and profit (`$145,454.95`, `17.40%` margin), anchored by **Copiers** (`$149,528.03` sales, `$55,617.82` profit, `37.20%` margin), **Phones** (`$330,007.05` sales, `$44,515.73` profit), and **Accessories** (`$167,380.32` sales, `$41,936.64` profit, `25.05%` margin).
- **High-Margin Office Supplies:** **Labels** (`44.42%` margin), **Paper** (`43.39%` margin, `$34,053.57` profit), and **Envelopes** (`42.27%` margin).
- **Loss-Making Sub-Categories:** Three sub-categories operate at a net loss:
  - **Tables:** `$206,965.53` sales, **`-$17,725.48` loss** (`-8.56%` margin, `26.13%` avg discount)
  - **Bookcases:** `$114,880.00` sales, **`-$3,472.56` loss** (`-3.02%` margin, `21.11%` avg discount)
  - **Supplies:** `$46,673.54` sales, **`-$1,189.10` loss** (`-2.55%` margin)

---

## 3. Top 10 Products & Bottom 10 Loss-Making Products

### Top 10 Products by Revenue
1. **Canon imageCLASS 2200 Advanced Copier** (`Technology / Copiers`) — `$61,599.82` sales, `$25,199.93` profit (`40.91%` margin)
2. **Fellowes PB500 Electric Punch Plastic Comb Binding Machine** (`Office Supplies / Binders`) — `$27,453.38` sales, `$7,753.04` profit (`28.24%`)
3. **Cisco TelePresence System EX90 Videoconferencing Unit** (`Technology / Machines`) — `$22,638.48` sales, **`-$1,811.08` loss** (`-8.00%`)
4. **HON 5400 Series Task Chairs for Big and Tall** (`Furniture / Chairs`) — `$21,870.58` sales, `$0.00` profit (`0.00%`)
5. **GBC DocuBind TL300 Electric Binding System** (`Office Supplies / Binders`) — `$19,823.48` sales, `$2,233.51` profit (`11.27%`)
6. **GBC Ibimaster 500 Manual ProClick Binding System** (`Office Supplies / Binders`) — `$19,024.50` sales, `$760.98` profit (`4.00%`)
7. **Hewlett Packard LaserJet 3310 Copier** (`Technology / Copiers`) — `$18,839.69` sales, `$6,983.88` profit (`37.07%`)
8. **HP Designjet T520 Inkjet Large Format Printer - 24" Color** (`Technology / Machines`) — `$18,374.90` sales, `$4,094.98` profit (`22.29%`)
9. **GBC DocuBind P400 Electric Binding System** (`Office Supplies / Binders`) — `$17,965.07` sales, **`-$1,878.17` loss** (`-10.45%`)
10. **High Speed Automatic Electric Letter Opener** (`Office Supplies / Supplies`) — `$17,030.31` sales, **`-$262.00` loss** (`-1.54%`)

> **Key Revenue Trap:** 4 of the Top 10 highest-revenue products generate zero or negative profit (`Cisco EX90`, `HON 5400 Task Chairs`, `GBC DocuBind P400`, `High Speed Electric Letter Opener`).

### Top 5 Products by Net Profit
1. **Canon imageCLASS 2200 Advanced Copier** — `$25,199.93` (`40.91%` margin)
2. **Fellowes PB500 Electric Punch Binding Machine** — `$7,753.04` (`28.24%`)
3. **Hewlett Packard LaserJet 3310 Copier** — `$6,983.88` (`37.07%`)
4. **Canon PC1060 Personal Laser Copier** — `$4,570.93` (`39.34%`)
5. **HP Designjet T520 Large Format Printer** — `$4,094.98` (`22.29%`)

### Bottom 10 Loss-Making Products
| Rank | Product Name | Category / Sub-Category | Avg Discount | Sales ($) | Net Loss ($) |
|---:|---|---|---:|---:|---:|
| 1 | Cubify CubeX 3D Printer Double Head Print | Technology / Machines | 53.33% | 11,099.96 | **-8,879.97** |
| 2 | Lexmark MX611dhe Monochrome Laser Printer | Technology / Machines | 40.00% | 16,829.90 | **-4,589.97** |
| 3 | Cubify CubeX 3D Printer Triple Head Print | Technology / Machines | 50.00% | 7,999.98 | **-3,839.99** |
| 4 | Chromcraft Bull-Nose Wood Oval Conference Tables | Furniture / Tables | 28.00% | 9,917.64 | **-2,876.12** |
| 5 | Bush Advantage Collection Racetrack Conference Table | Furniture / Tables | 35.00% | 9,544.72 | **-1,934.40** |
| 6 | GBC DocuBind P400 Electric Binding System | Office Supplies / Binders | 45.00% | 17,965.07 | **-1,878.17** |
| 7 | Cisco TelePresence System EX90 Videoconferencing Unit | Technology / Machines | 50.00% | 22,638.48 | **-1,811.08** |
| 8 | Martin Yale Chadless Opener Electric Letter Opener | Office Supplies / Supplies | 10.00% | 16,656.20 | **-1,299.18** |
| 9 | Balt Solid Wood Round Tables | Furniture / Tables | 20.00% | 6,518.75 | **-1,201.06** |
| 10 | BoxOffice By Design Rectangular & Half-Moon Tables | Furniture / Tables | 48.33% | 1,706.25 | **-1,148.44** |

---

## 4. Yearly & Monthly Sales Trends

- **Consistent Multi-Year Expansion (2014–2017):**
  - **2014:** `$483,966.13` sales, `$49,556.03` profit (`10.24%` margin, `969` orders)
  - **2015:** `$470,532.51` sales (`-2.78%` YoY), `$61,618.60` profit (`+24.34%` YoY, `13.10%` margin)
  - **2016:** `$609,205.60` sales (`+29.47%` YoY), `$81,795.17` profit (`+32.74%` YoY, `13.43%` margin)
  - **2017:** `$733,215.26` sales (`+20.36%` YoY), `$93,439.27` profit (`+14.24%` YoY, `12.74%` margin)
- **Strong Q4 & September Seasonality:** Across 2014–2017 combined, **November** (`$352,461.07`), **December** (`$325,293.50`), and **September** (`$307,649.95`) account for **`42.9%`** of all revenue, while **February** (`$59,751.25`) and **January** (`$94,924.84`) are the slowest months. The single highest-revenue month was **November 2017 (`$118,447.82`)**.

---

## 5. Discount vs. Profitability Impact (Primary Profit Leak)

| Discount Band | Order Lines | Sales ($) | Profit ($) | Profit Margin | Loss-Making Lines | Loss Rate |
|---|---:|---:|---:|---:|---:|---:|
| **0% (No Discount)** | 4,798 | 1,087,908.47 | **320,987.60** | **+29.51%** | 0 | 0.00% |
| **1–10%** | 94 | 54,369.35 | 9,029.18 | +16.61% | 4 | 4.26% |
| **11–20%** | 3,709 | 792,152.89 | 91,756.30 | +11.58% | 519 | 13.99% |
| **21–40%** | 459 | 233,856.53 | **-35,805.41** | **-15.31%** | 414 | **90.20%** |
| **>40%** | 933 | 128,632.25 | **-99,558.59** | **-77.40%** | 933 | **100.00%** |

- **Critical Finding:** Every single order line discounted above `40%` (`933` lines) lost money, and `90.20%` of lines in the `21–40%` band lost money. Together, discounts exceeding `20%` (`1,392` lines, `15.78%` of revenue) eroded **`-$135,364.00`** in net profit.

---

## 6. Customer Segments & Shipping Operations

- **Segments:** **Consumer** (`50.56%` of sales, `$1,161,401.34`, `11.55%` margin), **Corporate** (`30.74%` of sales, `$706,146.37`, `13.03%` margin), **Home Office** (`18.69%` of sales, `$429,371.78`, highest margin at `14.05%`).
- **Repeat Retention:** `781` of `793` customers (`98.49%`) placed more than one order, driving `$2,291,751.85` (`99.78%` of total sales).
- **Shipping:** `Standard Class` handles `2,994` orders (`5.01` avg days), `Second Class` `964` (`3.24` days), `First Class` `787` (`2.18` days, highest margin `13.93%`), and `Same Day` `264` (`0.04` days).

---

## 7. Actionable Recommendations for Management

1. **Cap Routine Discounts at `20%` & Require VP Approval Above `20%`:** Eliminating or repricing the `>40%` discount tier (`-$99,558.59` loss) and curbing `21–40%` discounts (`-$35,805.41` loss) directly targets `$135K+` in avoidable margin leakage.
2. **Restructure Furniture (`Tables` & `Bookcases`) Pricing & Freight:** Audit supplier costs and bundling for `Tables` (`-$17,725.48` loss) and `Bookcases` (`-$3,472.56` loss), especially in `Central` and `East` states (`Texas`, `Illinois`, `Ohio`, `Pennsylvania`).
3. **Audit High-Revenue Loss Leaders (`Machines` & `Binders`):** Remove `40–53%` promotional markdowns on high-ticket hardware (`Cubify CubeX 3D Printers`, `Lexmark MX611dhe`, `Cisco EX90`, `GBC DocuBind P400`).
4. **Scale High-Margin `Technology` & `Home Office` Campaigns:** Prioritize `Copiers`, `Accessories`, and `Home Office` B2B bundles during the **September–December** Q4 peak (`42.9%` of annual sales).
5. **Replicate `West` & `East` Pricing Playbook in `Central`:** Investigate why `Texas` (`-15.12%` margin) and `Illinois` (`-15.73%` margin) rely heavily on deep discounting compared to `California` (`+16.69%`) and `New York` (`+23.82%`).
