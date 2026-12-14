"""Data loading and cleaning utilities for Student Performance Analyzer."""
from pathlib import Path
import json
import pandas as pd

SUBJECTS = ["Math", "Python", "Statistics", "DBMS", "English"]
NUMERIC_COLUMNS = ["Attendance_Pct", "Study_Hours_Per_Week"] + SUBJECTS

def load_data(data_dir="."):
    """Load the student and department CSV files with clear error handling."""
    data_dir = Path(data_dir)
    try:
        students = pd.read_csv(data_dir / "student_performance.csv")
        departments = pd.read_csv(data_dir / "department_info.csv")
    except FileNotFoundError as exc:
        raise FileNotFoundError(
            f"Required CSV file was not found in {data_dir.resolve()}. "
            "Keep both source CSV files beside the Python modules."
        ) from exc
    except (pd.errors.ParserError, UnicodeDecodeError) as exc:
        raise ValueError(f"Could not read a CSV file: {exc}") from exc
    else:
        return students, departments
    finally:
        print("Data loading attempt completed.")

def clean_data(raw):
    """Remove duplicates, standardize fields, impute missing values and cap outliers."""
    df = raw.copy()
    before_rows = len(df)
    before_missing = int(df.isna().sum().sum())
    df = df.drop_duplicates().copy()

    # Standardize text fields and inconsistent gender values.
    text_cols = ["Name", "Gender", "Department", "Section", "Internet_Access",
                 "Parental_Education", "Extracurricular"]
    for col in text_cols:
        df[col] = df[col].astype("string").str.strip()
    df["Name"] = df["Name"].str.title()
    df["Gender"] = df["Gender"].str.lower().replace({
        "male": "Male", "female": "Female", "m": "Male", "f": "Female"
    }).str.title()
    df["Internet_Access"] = df["Internet_Access"].str.title()
    df["Department"] = df["Department"].str.upper()

    # Convert invalid numeric text to missing values before imputing.
    for col in NUMERIC_COLUMNS:
        df[col] = pd.to_numeric(df[col], errors="coerce")

    # Study hours cannot be negative. Treat negative entries as invalid.
    df.loc[df["Study_Hours_Per_Week"] < 0, "Study_Hours_Per_Week"] = pd.NA

    # Impute numerical values with department median, then overall median.
    for col in NUMERIC_COLUMNS:
        department_medians = df.groupby("Department", dropna=False)[col].transform("median")
        df[col] = df[col].fillna(department_medians).fillna(df[col].median())

    # Fill missing categorical values with the most frequent value.
    for col in ["Gender", "Parental_Education", "Extracurricular"]:
        mode = df[col].mode(dropna=True)
        fill_value = mode.iloc[0] if not mode.empty else "Unknown"
        df[col] = df[col].fillna(fill_value)
    df["Internet_Access"] = df["Internet_Access"].fillna("Unknown")

    # Cap IQR outliers in study hours and Statistics marks (retain records).
    outlier_summary = {}
    for col in ["Study_Hours_Per_Week", "Statistics"]:
        q1, q3 = df[col].quantile([0.25, 0.75])
        iqr = q3 - q1
        lower, upper = q1 - 1.5 * iqr, q3 + 1.5 * iqr
        count = int(((df[col] < lower) | (df[col] > upper)).sum())
        df[col] = df[col].clip(lower=lower, upper=upper)
        outlier_summary[col] = {"lower_bound": float(lower), "upper_bound": float(upper),
                                "values_capped": count}

    df["Exam_Date"] = pd.to_datetime(df["Exam_Date"], format="%d-%m-%Y", errors="coerce")
    if df["Exam_Date"].isna().any():
        df["Exam_Date"] = df["Exam_Date"].fillna(df["Exam_Date"].mode().iloc[0])

    df["Total"] = df[SUBJECTS].sum(axis=1)
    df["Average"] = df[SUBJECTS].mean(axis=1).round(2)
    df["Grade"] = df["Average"].apply(calculate_grade)
    df["Result"] = df["Average"].ge(40).map({True: "Pass", False: "Fail"})

    metadata = {
        "rows_before_cleaning": before_rows,
        "rows_after_cleaning": len(df),
        "duplicate_rows_removed": before_rows - len(df),
        "missing_cells_before_cleaning": before_missing,
        "missing_cells_after_cleaning": int(df.isna().sum().sum()),
        "outliers": outlier_summary,
    }
    return df, metadata

def calculate_grade(marks, pass_mark=40):
    """Return a simple grade based on average marks."""
    if pd.isna(marks) or marks < pass_mark:
        return "F"
    if marks >= 90:
        return "A+"
    if marks >= 80:
        return "A"
    if marks >= 70:
        return "B"
    if marks >= 60:
        return "C"
    if marks >= 50:
        return "D"
    return "E"

def save_outputs(cleaned, metadata, output_dir="."):
    output_dir = Path(output_dir)
    output_dir.mkdir(parents=True, exist_ok=True)
    export_df = cleaned.copy()
    export_df["Exam_Date"] = export_df["Exam_Date"].dt.strftime("%d-%m-%Y")
    export_df.to_csv(output_dir / "cleaned_students.csv", index=False)
    with open(output_dir / "summary.json", "w", encoding="utf-8") as file:
        json.dump(metadata, file, indent=4)
