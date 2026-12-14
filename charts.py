"""Matplotlib dashboard generation."""
from pathlib import Path
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd
from loader import SUBJECTS

def create_dashboard(analysis, output_path="dashboard.png"):
    df = analysis["merged"]
    fig, axes = plt.subplots(2, 3, figsize=(16, 10))
    fig.suptitle("Student Performance Analyzer Dashboard", fontsize=18, fontweight="bold")

    dept = analysis["department"].sort_values("Average_Marks")
    axes[0, 0].barh(dept["Department"], dept["Average_Marks"])
    axes[0, 0].set_title("Average Marks by Department")
    axes[0, 0].set_xlabel("Average marks")

    axes[0, 1].hist(df["Average"], bins=15, edgecolor="black")
    axes[0, 1].set_title("Distribution of Student Average")
    axes[0, 1].set_xlabel("Average marks")
    axes[0, 1].set_ylabel("Number of students")

    axes[0, 2].scatter(df["Study_Hours_Per_Week"], df["Average"], alpha=0.55)
    axes[0, 2].set_title("Study Hours vs Average")
    axes[0, 2].set_xlabel("Study hours per week")
    axes[0, 2].set_ylabel("Average marks")

    axes[1, 0].boxplot([df[s] for s in SUBJECTS], tick_labels=SUBJECTS)
    axes[1, 0].set_title("Marks Distribution by Subject")
    axes[1, 0].set_ylabel("Marks")

    grade_counts = df["Grade"].value_counts().reindex(["A+", "A", "B", "C", "D", "E", "F"]).dropna()
    axes[1, 1].pie(grade_counts, labels=grade_counts.index, autopct="%1.1f%%", startangle=90)
    axes[1, 1].set_title("Grade Distribution")

    by_date = df.groupby("Exam_Date")["Average"].mean().sort_index()
    axes[1, 2].plot(by_date.index, by_date.values, marker="o")
    axes[1, 2].set_title("Average Marks by Exam Date")
    axes[1, 2].set_xlabel("Exam date")
    axes[1, 2].set_ylabel("Average marks")
    axes[1, 2].tick_params(axis="x", rotation=45)

    for ax in axes.flat:
        ax.grid(alpha=0.2)
    fig.tight_layout(rect=[0, 0, 1, 0.96])
    output_path = Path(output_path)
    output_path.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(output_path, dpi=180, bbox_inches="tight")
    plt.close(fig)
    return output_path
