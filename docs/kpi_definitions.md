# KPI Definitions & Metric Governance

All KPIs below are reconciled across **Python/Pandas**, **Oracle SQL**, and **Power BI DAX**.

| KPI | Business Definition | Mathematical Formula | Oracle SQL Expression | Power BI DAX Measure | Baseline Value |
|---|---|---|---|---|---:|
| **Total Sales** | Net sales revenue after line-item discounts | $\sum \text{Sales}$ | `ROUND(SUM(SALES), 4)` | `SUM(FACT_SALES[sales])` | `$2,296,919.4883` |
| **Total Profit** | Net profit (or loss) across all order lines | $\sum \text{Profit}$ | `ROUND(SUM(PROFIT), 4)` | `SUM(FACT_SALES[profit])` | `$286,409.0805` |
| **Total Quantity** | Total product units sold | $\sum \text{Quantity}$ | `SUM(QUANTITY)` | `SUM(FACT_SALES[quantity])` | `37,871` |
| **Total Orders** | Unique customer orders (not line items) | $\lvert\{\text{Order ID}\}\rvert$ | `COUNT(DISTINCT ORDER_ID)` | `DISTINCTCOUNT(FACT_SALES[order_id])` | `5,009` |
| **Average Order Value (AOV)** | Mean net revenue per distinct order | $\frac{\text{Total Sales}}{\text{Total Orders}}$ | `ROUND(SUM(SALES) / NULLIF(COUNT(DISTINCT ORDER_ID), 0), 2)` | `DIVIDE([Total Sales], [Total Orders], 0)` | `$458.56` |
| **Profit Margin %** | Net profit as a percentage of net revenue | $\frac{\text{Total Profit}}{\text{Total Sales}}$ | `ROUND((SUM(PROFIT) / NULLIF(SUM(SALES), 0)) * 100, 2)` | `DIVIDE([Total Profit], [Total Sales], 0)` | `12.47%` |
| **Total Customers** | Distinct customers who placed >= 1 order | $\lvert\{\text{Customer Key}\}\rvert$ | `COUNT(DISTINCT CUSTOMER_KEY)` | `DISTINCTCOUNT(FACT_SALES[customer_key])` | `793` |
| **Total Products** | Distinct product SKUs sold | $\lvert\{\text{Product Key}\}\rvert$ | `COUNT(DISTINCT PRODUCT_KEY)` | `DISTINCTCOUNT(FACT_SALES[product_key])` | `1,894` |
| **Average Discount** | Mean discount rate across order lines | $\frac{1}{N}\sum \text{Discount}$ | `ROUND(AVG(DISCOUNT) * 100, 2)` | `AVERAGE(FACT_SALES[discount])` | `15.62%` |
| **MoM Sales Growth %** | Month-over-Month revenue percentage change | $\frac{\text{Sales}_t - \text{Sales}_{t-1}}{\text{Sales}_{t-1}}$ | `LAG(MONTHLY_SALES)` window diff / prev | `DIVIDE([Total Sales] - [Previous Month Sales], [Previous Month Sales])` | Varies by month |
| **YoY Sales Growth %** | Year-over-Year revenue percentage change | $\frac{\text{Sales}_y - \text{Sales}_{y-1}}{\text{Sales}_{y-1}}$ | `LAG(YEARLY_SALES)` window diff / prev | `DIVIDE([Total Sales] - [Previous Year Sales], [Previous Year Sales])` | `+20.36%` (2017) |
| **Sales Contribution %** | Segment/region/category share of visible total | $\frac{\text{Sales}_{\text{slice}}}{\text{Sales}_{\text{selected total}}}$ | `SUM(SALES) / SUM(SUM(SALES)) OVER ()` | `DIVIDE([Total Sales], CALCULATE([Total Sales], ALLSELECTED()), 0)` | Sums to `100.00%` |
| **Running Total Sales** | Cumulative revenue across chronological time | $\sum_{i \le t} \text{Sales}_i$ | `SUM(MONTHLY_SALES) OVER (ORDER BY YEAR, MONTH_NUM)` | `CALCULATE([Total Sales], FILTER(ALLSELECTED(DIM_DATE[full_date]), DIM_DATE[full_date] <= MAX(DIM_DATE[full_date])))` | Ends at `$2,296,919.49` |
| **Average Shipping Days** | Average calendar days from order to shipment | $\frac{1}{N}\sum (\text{Ship Date} - \text{Order Date})$ | `ROUND(AVG(SHIPPING_DAYS), 2)` | `AVERAGE(FACT_SALES[shipping_days])` | `3.96` days (`Standard Class`: `5.01`) |
