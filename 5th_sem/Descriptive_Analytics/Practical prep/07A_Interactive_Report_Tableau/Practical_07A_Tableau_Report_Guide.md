# Practical 7A: Interactive Report Development Using Tableau

## Aim
To design and build an interactive multi-sheet analytical report in **Tableau Desktop / Tableau Public** using the Retail Sales dataset (`../../BI/sales_data.csv`), incorporating calculated fields, parameters, filters, and dashboard actions.

> **Companion Output:** Run `Practical_07A_Tableau_Companion_Report.ipynb` to verify all aggregations and open `Tableau_Style_Sales_Report.html` in a browser for an interactive preview.

---

## Step-by-Step Tableau Build Procedure

### 1. Connect to Data & Prepare Schema
1. Open **Tableau Public / Desktop** -> **Connect -> Text File** -> select `Descriptive_Analytics/BI/sales_data.csv`.
2. Verify field types in the Data Source tab:
   - `Product_ID` -> String/Dimension
   - `Sale_Date` -> Date
   - `Sales_Amount`, `Quantity_Sold`, `Unit_Cost`, `Unit_Price`, `Discount` -> Number (Decimal/Whole)
   - `Region`, `Sales_Rep`, `Product_Category`, `Customer_Type`, `Payment_Method`, `Sales_Channel` -> String (Dimensions)

### 2. Create Calculated Fields
Go to **Analysis -> Create Calculated Field**:
1. **Estimated Profit:**
   ```tableau
   ([Unit_Price] - [Unit_Cost]) * [Quantity_Sold] * (1 - [Discount])
   ```
2. **Profit Margin %:**
   ```tableau
   SUM([Estimated Profit]) / SUM([Sales_Amount])
   ```
3. **Average Order Value (AOV):**
   ```tableau
   SUM([Sales_Amount]) / COUNT([sales_data.csv])
   ```

### 3. Build Individual Worksheets (Report Views)
- **Sheet 1: Regional Sales Performance (Bar Chart)**
  - Columns: `SUM(Sales_Amount)` | Rows: `Region` (sorted descending)
  - Color: `SUM(Estimated Profit)` | Label: `SUM(Sales_Amount)`
- **Sheet 2: Category & Channel Breakdown (Grouped/Stacked Bar)**
  - Columns: `Product_Category`, `Sales_Channel` | Rows: `SUM(Sales_Amount)`
  - Color: `Sales_Channel`
- **Sheet 3: Monthly Revenue Trend (Line Chart)**
  - Columns: `MONTH(Sale_Date)` (continuous) | Rows: `SUM(Sales_Amount)`
  - Color: `Region` (or single trendline with Forecast/Trend Line enabled)
- **Sheet 4: Sales Representative Scorecard (Highlight Table / Horizontal Bar)**
  - Rows: `Sales_Rep` | Columns: `Measure Values` (`Total Sales`, `Total Units`, `Estimated Profit`)

### 4. Assemble Interactive Report Dashboard
1. Click **New Dashboard** (Size: Automatic or Generic Desktop `1366 x 768`).
2. Drag Sheets 1–4 onto the canvas in a 2x2 layout with a top **KPI Title Banner**.
3. Enable **Use as Filter** on Sheet 1 (`Region`) and Sheet 2 (`Product_Category`) so clicking any bar cross-filters the entire report.
4. Add interactive right-side filters: `Region`, `Sales_Channel`, `Customer_Type`, and `Sale_Date` (Range slider), set to **Apply to Worksheets -> All Using This Data Source**.
5. Export via **File -> Export Packaged Workbook (.twbx)** or **Export as PDF / Image** for submission.

## Viva Quick-Check
- **Dimensions vs Measures:** Dimensions are qualitative/categorical attributes used to slice data (`Region`, `Category`); Measures are quantitative numerical metrics aggregated (`Sales_Amount`, `Quantity_Sold`).
- **Discrete (Blue) vs Continuous (Green) Pills:** Discrete creates headers/labels; Continuous creates axes.
- **Filter Actions:** Let users click a mark on one worksheet to dynamically filter target worksheets in the report.
