# Practical 5: Data Visualization Using Microsoft Excel

## Aim
To organize student performance records in Microsoft Excel, compute KPI metrics using Excel formulas (`COUNTA`, `AVERAGE`, `COUNTIF`, `IF`), summarize performance via Pivot Tables, and build an interactive **Student Performance Dashboard** with Bar, Pie, and Scatter charts.

## Dataset (`Student_Performance` Sheet in `Practical_05_Excel_Dashboard_Solution.xlsx`)
Columns: `Student_ID`, `Name`, `Department`, `Subject`, `Marks (100)`, `Attendance (%)`, `Result` (computed via `=IF(E2>=40,"Pass","Fail")`).

## Key Excel Formulas Used
| KPI Metric | Excel Formula | Expected Value |
|---|---|---:|
| **Total Students** | `=COUNTA(A2:A11)` | `10` |
| **Average Marks** | `=AVERAGE(E2:E11)` | `61.60` |
| **Passed Students** | `=COUNTIF(G2:G11,"Pass")` | `8` |
| **Failed Students** | `=COUNTIF(G2:G11,"Fail")` | `2` |
| **Pass Percentage (%)** | `=(C15/C13)*100` | `80.0%` |
| **Average Attendance (%)** | `=AVERAGE(F2:F11)` | `80.60%` |

## Pivot Table Steps (Exam Procedure)
1. Select the table range `A1:G11` -> **Insert -> PivotTable** (New Worksheet).
2. Drag `Result` into **Rows**.
3. Drag `Name` into **Values** (Count of Name), `Marks (100)` into **Values** (Average), and `Attendance (%)` into **Values** (Average).
4. Format averages to 2 decimal places.

## Dashboard Visuals Included in `Practical_05_Excel_Dashboard_Solution.xlsx`
1. **Bar/Column Chart:** Student Academic Performance (`Name` vs `Marks (100)`)
2. **Pie Chart:** Pass / Fail Distribution (`80% Pass`, `20% Fail`)
3. **Scatter Plot:** Relationship Between `Attendance (%)` and `Marks (100)`

## Viva Quick-Check
- **Difference between `COUNT` and `COUNTA`?** `COUNT` counts only numeric cells; `COUNTA` counts all non-empty cells (text + numbers).
- **Why use `COUNTIF`?** Counts cells matching a single condition (e.g. `"Pass"` or `">=40"`).
- **What does a Pivot Table do?** Dynamically groups, aggregates, and cross-tabulates tabular records without writing manual formulas.
