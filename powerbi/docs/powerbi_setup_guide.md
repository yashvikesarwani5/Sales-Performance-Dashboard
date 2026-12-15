# Power BI Desktop Setup & Completion Guide

## Status of Power BI Files in This Environment

Power BI Desktop (`PBIDesktop.exe`) is not installed in this environment, so a binary `.pbix` cannot be compiled headlessly here. Instead, this repository provides a **complete, valid Power BI Project (`.pbip`)** ready to open directly in Power BI Desktop:

- Project entry point: [Sales_Performance_Dashboard.pbip](file:///c:/Users/yashv/OneDrive/Desktop/Sales-Performance-Dashboard/powerbi/Sales_Performance_Dashboard.pbip)
- Semantic model (TMDL): [Sales_Performance_Dashboard.SemanticModel](file:///c:/Users/yashv/OneDrive/Desktop/Sales-Performance-Dashboard/powerbi/Sales_Performance_Dashboard.SemanticModel) (6 tables, 5 relationships, 3 hierarchies, 22 DAX measures)
- Report definition (PBIR): [Sales_Performance_Dashboard.Report](file:///c:/Users/yashv/OneDrive/Desktop/Sales-Performance-Dashboard/powerbi/Sales_Performance_Dashboard.Report) (custom theme + 4 main pages + 1 tooltip page)
- Theme & DAX backups: [sales_theme.json](file:///c:/Users/yashv/OneDrive/Desktop/Sales-Performance-Dashboard/powerbi/theme/sales_theme.json), [measures.dax](file:///c:/Users/yashv/OneDrive/Desktop/Sales-Performance-Dashboard/powerbi/dax/measures.dax)

---

## Step-by-Step Instructions to Finish & Save `.pbix`

### 1. Enable Preview Features (One-Time Setup in Power BI Desktop)
1. Open **Power BI Desktop** (recommended version: 2024 or newer).
2. Go to **File → Options and settings → Options → Preview features**.
3. Enable:
   - **Power BI Project (.pbip) save option**
   - **Store semantic model using TMDL format**
   - **Store reports using enhanced metadata format (PBIR)**
4. Restart Power BI Desktop if prompted.

### 2. Open the Project & Load Data
1. Double-click `powerbi/Sales_Performance_Dashboard.pbip` (or **File → Open report** and select `.pbip`).
2. If your repository is cloned to a different path on another PC:
   - Click **Transform data → Edit parameters**.
   - Update `DataFolderPath` to `<your-repo-path>\data\processed`.
3. Click **Refresh** on the Home ribbon to load all 5 CSVs into the semantic model.

### 3. Verify Model & Reconciliation Numbers
1. Switch to **Model view** and verify:
   - 4 active `*:1` single-direction relationships (`customer_key`, `product_key`, `geography_key`, `order_date_key`).
   - 1 inactive `*:1` dashed relationship (`FACT_SALES[ship_date_key]` → `DIM_DATE[date_key]`).
2. Create a quick verification card or table and confirm exact baseline totals (no slicers selected):
   - **Total Sales:** `$2,296,919.49` (`2,296,919.4883`)
   - **Total Profit:** `$286,409.08` (`286,409.0805`)
   - **Total Quantity:** `37,871`
   - **Total Orders:** `5,009`
   - **Profit Margin %:** `12.47%`

### 4. Verify Visuals & Export the Genuine `.pbix` File
All 5 pages (`Sales Overview`, `Product Analysis`, `Regional Analysis`, `Customer Analysis`, `Order Tooltip`), 58 PBIR visual definitions (`visual.json`), horizontal `pageNavigator`, and `BookmarkResetFilters` are already built in [Sales_Performance_Dashboard.Report](file:///c:/Users/yashv/OneDrive/Desktop/Sales-Performance-Dashboard/powerbi/Sales_Performance_Dashboard.Report):
1. Click through all 4 visible pages to verify charts, Top 10 filters, Regional state bar charts, and synced slicers.
   - *(Note: The Regional Analysis page uses `Top 10 States by Sales` (`clusteredBarChart`) instead of `filledMap` so it renders cleanly even if **Map and Filled Map visuals** are disabled under **File → Options and settings → Options → Global → Security** or blocked by tenant policy. If you prefer a map visual on an enabled tenant, enable **Use Map and Filled Map visuals** in Options → Security and switch `p3_sales_state_top10` to Filled Map.)*
2. Hover over data points to verify the `Order Tooltip` page renders cleanly.
3. Click **File → Save as** → **Power BI report files (`*.pbix`)** and save as `powerbi/Sales_Performance_Dashboard.pbix`.
