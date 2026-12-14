"""Run the Student Performance Analyzer project."""
from pathlib import Path
import json
from loader import load_data, clean_data, save_outputs
from analysis import build_analysis, get_numpy_summary, python_core_demo, Student, TopperStudent, average, run_menu
from charts import create_dashboard

def main():
    project_dir = Path(__file__).resolve().parent
    raw, departments = load_data(project_dir)
    print(f"Original dataset shape: {raw.shape}")
    print("\\nDataset preview:")
    print(raw.head())
    print("\\nDataset information:")
    raw.info()
    print("\\nDescriptive statistics:")
    print(raw.describe(include="all").transpose())

    cleaned, cleaning_meta = clean_data(raw)
    save_outputs(cleaned, cleaning_meta, project_dir)
    results = build_analysis(cleaned, departments)

    # Python core data structures and comprehensions.
    demo = python_core_demo(cleaned)
    print("\\nPython core demo: first five records, tuple, set, comprehensions, map/filter")
    print("High performers in sample:", demo[3])
    print("Student ID to total marks:", demo[4])

    # Functions, default/keyword arguments, *args, lambda/map/filter.
    print("Grade example:", __import__("loader").calculate_grade(82, pass_mark=40))
    print("Average using *args:", average(78, 82, 91))
    print("Lambda/map example:", demo[5], "| filter example:", demo[6])

    # OOP, inheritance and polymorphism.
    first = cleaned.iloc[0]
    marks = [first[s] for s in ["Math", "Python", "Statistics", "DBMS", "English"]]
    student = Student(first["Student_ID"], first["Name"], marks)
    topper = TopperStudent(first["Student_ID"], first["Name"], marks)
    print("Student remark:", student.get_remark())
    print("TopperStudent remark (overridden):", topper.get_remark())

    numpy_summary = get_numpy_summary(cleaned)
    print("\\nNumPy summary:")
    print(json.dumps(numpy_summary, indent=2))
    print("\\nTop 10 students:")
    print(results["top10"].to_string(index=False))
    print("\\nDepartment analysis:")
    print(results["department"].to_string(index=False))
    print("\\nCorrelation:")
    print(results["correlation"].round(3))
    print("\\nCovariance:")
    print(results["covariance"].round(3))
    print("\\nAt-risk students:", len(results["risk"]))
    print("\\nMissing values after cleaning:", results["missing_report"]["remaining_missing_values"])

    summary = {
        "cleaning": cleaning_meta,
        "numpy": numpy_summary,
        "department_performance": results["department"].round(2).to_dict(orient="records"),
        "top_10_students": results["top10"].to_dict(orient="records"),
        "correlation": results["correlation"].round(4).to_dict(),
        "covariance": results["covariance"].round(4).to_dict(),
        "statistics": results["statistics"],
        "at_risk_student_count": int(len(results["risk"])),
        "missing_report": results["missing_report"]
    }
    with open(project_dir / "summary.json", "w", encoding="utf-8") as file:
        json.dump(summary, file, indent=4, default=str)

    create_dashboard(results, project_dir / "dashboard.png")
    print("\\nSaved: cleaned_students.csv, summary.json, dashboard.png")
    print("Run the interactive menu? (y/n)")
    if input().strip().lower() == "y":
        run_menu(cleaned)

if __name__ == "__main__":
    try:
        main()
    except (FileNotFoundError, ValueError, KeyError) as error:
        print(f"Project error: {error}")
