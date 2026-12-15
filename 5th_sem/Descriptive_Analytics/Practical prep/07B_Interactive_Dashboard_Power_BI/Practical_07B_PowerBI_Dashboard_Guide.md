# Practical 7B: Interactive Dashboard Development Using Power BI

## Aim
To design, model, and publish an interactive Business Intelligence dashboard in **Microsoft Power BI Desktop** on retail sales data (`../../BI/sales_data.csv` & reference `../../BI/28_oct.pbix`), integrating Power Query ETL, DAX measures, KPI cards, visuals, and dynamic slicers.

> **Companion Output:** Run `Practical_07B_PowerBI_DAX_Verification.ipynb` to verify exact DAX results and open `PowerBI_Style_Sales_Dashboard.html` in a browser.

---

## Step-by-Step Power BI Build Procedure

### 1. Data Ingestion & Power Query ETL
1. Open **Power BI Desktop** -> **Get Data -> Text/CSV** -> load `Descriptive_Analytics/BI/sales_data.csv`.
2. Click **Transform Data** to open **Power Query Editor**:
   - Verify data types (`Sale_Date` as Date, `Sales_Amount`/`Unit_Price`/`Unit_Cost`/`Discount` as Decimal Number, `Quantity_Sold` as Whole Number).
   - Remove null or duplicate rows (`Home -> Remove Rows -> Remove Blank Rows / Duplicates`).
   - Add derived date columns (`Add Column -> Date -> Month / Quarter / Year`) if needed.
   - Click **Close & Apply**.

### 2. Core DAX Measures
Go to **Modeling -> New Measure** and create:
```dax
Total Sales = SUM(sales_data[Sales_Amount])

Total Units = SUM(sales_data[Quantity_Sold])

Total Orders = COUNTROWS(sales_data)

Average Order Value = DIVIDE([Total Sales], [Total Orders], 0)

Total Profit = SUMX(
    sales_data,
    (sales_data[Unit_Price] - sales_data[Unit_Cost]) * sales_data[Quantity_Sold] * (1 - sales_data[Discount])
)

Profit Margin % = DIVIDE([Total Profit], [Total Sales], 0)
```

### 3. Dashboard Layout & Visuals
1. **Top Row — KPI Cards (4 Cards):**
   - `Total Sales`, `Total Units`, `Average Order Value`, `Total Profit` (or `Profit Margin %`).
2. **Middle Row:**
   - **Clustered Bar Chart:** `Total Sales` by `Region`.
   - **Donut Chart:** `Total Sales` by `Product_Category`.
   - **Line Chart:** `Total Sales` over `Sale_Date` (Month hierarchy for Drill-Down).
3. **Bottom Row:**
   - **Horizontal Bar Chart:** `Total Sales` by `Sales_Rep`.
   - **Stacked Column Chart:** `Total Sales` by `Payment_Method` & `Sales_Channel`.
4. **Interactive Slicers (Left/Top Panel):**
   - `Region` (Dropdown / Tile slicer), `Sales_Channel` (`Online` vs `Retail`), `Customer_Type` (`New` vs `Returning`), and `Sale_Date` (Between slider).
5. Enable **Edit Interactions** so slicers and visuals cross-filter smoothly. Save as `.pbix`.

## Viva Quick-Check
- **Power Query (M) vs DAX:** Power Query transforms and shapes data *during refresh/ETL*; DAX computes dynamic aggregations *at query/filter time* inside the model.
- **`SUM` vs `SUMX`:** `SUM` aggregates a single column; `SUMX` iterates row-by-row over a table to evaluate an expression before summing.
- **Star Schema:** Central Fact table (`sales_data`) linked via 1-to-many relationships to Dimension tables (`Calendar`, `Product`, `Region`).
