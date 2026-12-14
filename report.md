# Student Performance Analyzer — One-page Report

## Objective
Analyze student academic performance using Python, NumPy, Pandas, basic statistics and Matplotlib. The project identifies data-quality issues, compares performance groups and highlights students who may need support.

## Data preparation
The source dataset contained **510 rows and 16 columns**. Cleaning removed **10 exact duplicate rows**, leaving **500 records**. There were **280 missing cells** before cleaning and **0** after cleaning. Gender text was standardized, negative study-hour entries were treated as invalid, missing values were imputed, IQR outliers were capped in study hours and Statistics marks, and exam dates were converted to datetime. Five subject marks were used to calculate Total, Average, Grade and Result.

## Five key insights
1. **Study hours and marks:** Study hours have a positive correlation with average marks (**r ≈ 0.785**) in this dataset. This is an association, not proof that study time alone causes higher marks.
2. **Attendance and marks:** Attendance has a moderate positive correlation with average marks (**r ≈ 0.426**). Attendance may be a useful early-support indicator.
3. **Department comparison:** Mechanical has the highest average (**≈ 61.83**), closely followed by ECE (**≈ 61.68**). Department averages are relatively close.
4. **Subject to strengthen:** Statistics has the lowest mean mark (**≈ 55.54**), while English has the highest (**≈ 64.24**). Statistics may deserve additional practice/support.
5. **Students needing attention:** **49 students** meet the project risk rule (average below 40 OR attendance below 65%). Of these, 8 have an average below 40 and 46 have attendance below 65%; the groups overlap.

## Internet access comparison
Students recorded as having internet access have a higher average (**≈ 60.83**) than students without access (**≈ 57.24**). This descriptive difference does not establish a causal effect; other factors may contribute.

## Conclusion
The cleaned dataset and dashboard provide a reusable overview of academic performance. Study hours, attendance and subject-level results can help educators identify patterns and plan targeted support. The analysis is descriptive and should be interpreted alongside classroom context.

## Deliverables
- Python source modules: `main.py`, `loader.py`, `analysis.py`, `charts.py`
- `cleaned_students.csv` and `summary.json`
- `dashboard.png`
- This report
