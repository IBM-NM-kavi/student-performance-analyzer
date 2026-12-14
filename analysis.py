"""Statistical analysis and OOP models for Student Performance Analyzer."""
from collections import Counter
import numpy as np
import pandas as pd
from loader import SUBJECTS, calculate_grade

class Student:
    def __init__(self, student_id, name, marks):
        self.student_id = student_id
        self.name = name
        self._marks = list(marks)  # protected-style attribute for classroom demonstration

    def get_average(self):
        return float(np.mean(self._marks))

    def get_remark(self):
        return "Good effort. Keep improving."

class TopperStudent(Student):
    def get_remark(self):
        return "Excellent performance. Keep it up!"

def average(*marks):
    """Calculate average using variable-length positional arguments."""
    return sum(marks) / len(marks) if marks else 0

def get_numpy_summary(df):
    marks_array = df[SUBJECTS].to_numpy(dtype=float)
    # Reshape is demonstrated without changing the source dataframe.
    flattened = marks_array.reshape(-1)
    grace_marks_demo = np.minimum(marks_array + 5, 100)
    return {
        "shape": list(marks_array.shape),
        "dimensions": int(marks_array.ndim),
        "reshaped_shape": list(flattened.reshape(-1, len(SUBJECTS)).shape),
        "subject_mean": dict(zip(SUBJECTS, marks_array.mean(axis=0).round(2).tolist())),
        "subject_max": dict(zip(SUBJECTS, marks_array.max(axis=0).tolist())),
        "subject_min": dict(zip(SUBJECTS, marks_array.min(axis=0).tolist())),
        "grace_marks_demo_first_row": grace_marks_demo[0].tolist(),
    }

def build_analysis(cleaned, departments):
    departments = departments.copy()
    departments["Department"] = departments["Department"].astype("string").str.strip().str.upper()
    merged = cleaned.merge(departments, on="Department", how="left")
    top10 = merged.nlargest(10, "Average")[
        ["Student_ID", "Name", "Department", "Average", "Grade", "Result"]
    ]
    department = merged.groupby("Department", as_index=False).agg(
        Student_Count=("Student_ID", "count"),
        Average_Marks=("Average", "mean"),
        Attendance=("Attendance_Pct", "mean")
    ).sort_values("Average_Marks", ascending=False)
    section = merged.groupby("Section")["Average"].mean().sort_values(ascending=False)
    gender = merged.groupby("Gender")["Average"].mean().sort_values(ascending=False)
    correlation = merged[["Study_Hours_Per_Week", "Attendance_Pct", "Average"]].corr()
    covariance = merged[["Study_Hours_Per_Week", "Attendance_Pct", "Average"]].cov()
    statistics = {}
    for col in SUBJECTS + ["Average", "Attendance_Pct", "Study_Hours_Per_Week"]:
        s = merged[col]
        mode_values = s.mode().tolist()
        statistics[col] = {
            "mean": float(s.mean()), "median": float(s.median()),
            "mode": mode_values[:3], "variance": float(s.var()),
            "standard_deviation": float(s.std()),
            "percentiles": {str(p): float(s.quantile(p / 100)) for p in [25, 50, 75, 90]}
        }
    risk = merged[(merged["Average"] < 40) | (merged["Attendance_Pct"] < 65)].copy()
    missing_report = {
        "remaining_missing_values": int(merged.isna().sum().sum()),
        "unique_counts": {col: int(merged[col].nunique()) for col in merged.columns}
    }
    return {
        "merged": merged, "top10": top10, "department": department,
        "section": section, "gender": gender, "correlation": correlation,
        "covariance": covariance, "statistics": statistics, "risk": risk,
        "missing_report": missing_report
    }

def python_core_demo(df):
    """Demonstrate list/dict/set/tuple, comprehensions and menu actions."""
    records = df.head(5).to_dict(orient="records")
    sample_tuple = tuple(df["Department"].head(5))
    unique_departments = set(df["Department"].unique())
    high_performers = [row["Name"] for row in records if row["Average"] > 75]
    id_total = {row["Student_ID"]: int(row["Total"]) for row in records}
    # map/filter/lambda examples
    doubled = list(map(lambda value: value * 2, [1, 2, 3]))
    passed_ids = list(filter(lambda value: value >= 40, df["Average"].head(5)))
    return records, sample_tuple, unique_departments, high_performers, id_total, doubled, passed_ids

def run_menu(df):
    """Interactive menu: student lookup, toppers and department count."""
    while True:
        print("\\nSTUDENT PERFORMANCE ANALYZER")
        print("1. Search student by ID")
        print("2. Display top 10 students")
        print("3. Student count by department")
        print("4. Exit")
        choice = input("Enter your choice: ").strip()
        if choice == "1":
            student_id = input("Enter Student ID: ").strip().upper()
            result = df[df["Student_ID"].str.upper() == student_id]
            if result.empty:
                print("Student ID not found.")
                continue
            print(result[["Student_ID", "Name", "Department", "Average", "Grade", "Result"]].to_string(index=False))
        elif choice == "2":
            print(df.nlargest(10, "Average")[["Student_ID", "Name", "Average", "Grade"]].to_string(index=False))
        elif choice == "3":
            print(df["Department"].value_counts().to_string())
        elif choice == "4":
            print("Thank you for using the analyzer.")
            break
        else:
            print("Invalid choice. Please enter 1, 2, 3 or 4.")
