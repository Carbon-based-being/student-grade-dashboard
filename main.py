"""
Student Grade Dashboard
Manage student grades, compute GWA, rankings, pass/fail status,
generate charts, and export a professional PDF class report.
"""

import csv
import os
import json
from datetime import datetime
import matplotlib
import matplotlib.pyplot as plt
import matplotlib.patches as mpatches
import numpy as np

from reportlab.lib.pagesizes import A4
from reportlab.lib import colors
from reportlab.lib.units import cm
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.platypus import (
    SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle,
    HRFlowable, Image, PageBreak
)
from reportlab.lib.enums import TA_CENTER, TA_LEFT, TA_RIGHT


# ---------------------------------------------------------------------------
# Configuration
# ---------------------------------------------------------------------------

DATA_FILE    = "students.json"
PASSING_MARK = 75.0

SUBJECTS = [
    "Mathematics",
    "Science",
    "English",
    "Filipino",
    "History",
    "P.E.",
]

GRADE_TABLE = [
    (97, 100, "A+", "Excellent"),
    (93,  96, "A",  "Excellent"),
    (90,  92, "A-", "Excellent"),
    (87,  89, "B+", "Very Good"),
    (83,  86, "B",  "Very Good"),
    (80,  82, "B-", "Good"),
    (77,  79, "C+", "Satisfactory"),
    (73,  76, "C",  "Satisfactory"),
    (70,  72, "C-", "Needs Improvement"),
    (0,   69, "F",  "Failed"),
]


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------

def letter_grade(avg: float) -> tuple[str, str]:
    for low, high, letter, remark in GRADE_TABLE:
        if low <= avg <= high:
            return letter, remark
    return "F", "Failed"


def compute_gwa(scores: dict) -> float:
    vals = [v for v in scores.values() if v is not None]
    return round(sum(vals) / len(vals), 2) if vals else 0.0


def passed(gwa: float) -> bool:
    return gwa >= PASSING_MARK


# ---------------------------------------------------------------------------
# Persistence
# ---------------------------------------------------------------------------

def load_students() -> list[dict]:
    if not os.path.exists(DATA_FILE):
        return []
    with open(DATA_FILE) as f:
        return json.load(f)


def save_students(students: list[dict]) -> None:
    with open(DATA_FILE, "w") as f:
        json.dump(students, f, indent=2)


def next_id(students: list[dict]) -> int:
    return max((s["id"] for s in students), default=0) + 1


def ranked(students: list[dict]) -> list[dict]:
    """Return students sorted by GWA descending with rank assigned."""
    sorted_s = sorted(students, key=lambda s: s["gwa"], reverse=True)
    for i, s in enumerate(sorted_s, 1):
        s["rank"] = i
    return sorted_s


# ---------------------------------------------------------------------------
# Add / Edit / Delete
# ---------------------------------------------------------------------------

def add_student(students: list[dict]) -> None:
    print("\n  -- Add Student --")
    name = input("  Full name: ").strip()
    if not name:
        print("  [!] Name cannot be empty.")
        return

    scores = {}
    print(f"\n  Enter scores (0–100) for each subject. Press Enter to skip.\n")
    for subj in SUBJECTS:
        while True:
            raw = input(f"    {subj}: ").strip()
            if raw == "":
                scores[subj] = None
                break
            try:
                val = float(raw)
                if 0 <= val <= 100:
                    scores[subj] = val
                    break
                else:
                    print("    [!] Enter a value between 0 and 100.")
            except ValueError:
                print("    [!] Invalid number.")

    gwa = compute_gwa(scores)
    letter, remark = letter_grade(gwa)
    student = {
        "id":      next_id(students),
        "name":    name,
        "scores":  scores,
        "gwa":     gwa,
        "letter":  letter,
        "remark":  remark,
        "passed":  passed(gwa),
        "added":   datetime.now().strftime("%Y-%m-%d"),
    }
    students.append(student)
    save_students(students)
    status = "✅ PASSED" if student["passed"] else "❌ FAILED"
    print(f"\n  ✔ Added {name} | GWA: {gwa} | {letter} — {remark} | {status}")


def edit_student(students: list[dict]) -> None:
    if not students:
        print("\n  No students yet.")
        return
    view_all(students)
    try:
        sid = int(input("\n  Enter student ID to edit: ").strip())
    except ValueError:
        print("  [!] Invalid ID.")
        return

    match = next((s for s in students if s["id"] == sid), None)
    if not match:
        print("  [!] Student not found.")
        return

    print(f"\n  Editing: {match['name']}")
    print("  Press Enter to keep current score.\n")
    for subj in SUBJECTS:
        current = match["scores"].get(subj)
        display = f"{current}" if current is not None else "not set"
        while True:
            raw = input(f"    {subj} [{display}]: ").strip()
            if raw == "":
                break
            try:
                val = float(raw)
                if 0 <= val <= 100:
                    match["scores"][subj] = val
                    break
                else:
                    print("    [!] Enter 0–100.")
            except ValueError:
                print("    [!] Invalid number.")

    match["gwa"]    = compute_gwa(match["scores"])
    match["letter"], match["remark"] = letter_grade(match["gwa"])
    match["passed"] = passed(match["gwa"])
    save_students(students)
    print(f"\n  ✔ Updated {match['name']} | GWA: {match['gwa']} | {match['letter']} — {match['remark']}")


def delete_student(students: list[dict]) -> None:
    if not students:
        print("\n  No students yet.")
        return
    view_all(students)
    try:
        sid = int(input("\n  Enter student ID to delete (0 to cancel): ").strip())
    except ValueError:
        print("  [!] Invalid ID.")
        return
    if sid == 0:
        return
    before = len(students)
    students[:] = [s for s in students if s["id"] != sid]
    if len(students) < before:
        save_students(students)
        print(f"  ✔ Student #{sid} deleted.")
    else:
        print("  [!] ID not found.")


# ---------------------------------------------------------------------------
# View
# ---------------------------------------------------------------------------

def view_all(students: list[dict]) -> None:
    if not students:
        print("\n  No students recorded yet.")
        return

    rs = ranked(students)
    print("\n  " + "=" * 80)
    print(f"  {'Rank':<5} {'ID':<5} {'Name':<22} {'GWA':>6}  {'Grade':<4} {'Status':<8}  Remark")
    print("  " + "-" * 80)
    for s in rs:
        status = "PASSED" if s["passed"] else "FAILED"
        print(
            f"  #{s['rank']:<4} {s['id']:<5} {s['name']:<22} "
            f"{s['gwa']:>6.2f}  {s['letter']:<4} {status:<8}  {s['remark']}"
        )
    print("  " + "=" * 80)
    passed_count = sum(1 for s in students if s["passed"])
    avg_gwa = round(sum(s["gwa"] for s in students) / len(students), 2)
    print(f"\n  Students: {len(students)}  |  Passed: {passed_count}  |  Failed: {len(students)-passed_count}  |  Class avg GWA: {avg_gwa}")


def view_student_detail(students: list[dict]) -> None:
    if not students:
        print("\n  No students yet.")
        return
    view_all(students)
    try:
        sid = int(input("\n  Enter student ID for details: ").strip())
    except ValueError:
        print("  [!] Invalid ID.")
        return

    match = next((s for s in students if s["id"] == sid), None)
    if not match:
        print("  [!] Not found.")
        return

    rs = ranked(students)
    rank = next(s["rank"] for s in rs if s["id"] == sid)
    print(f"\n  {'='*45}")
    print(f"  Student  : {match['name']}  (ID #{match['id']})")
    print(f"  Rank     : #{rank} of {len(students)}")
    print(f"  GWA      : {match['gwa']}  ({match['letter']} — {match['remark']})")
    print(f"  Status   : {'✅ PASSED' if match['passed'] else '❌ FAILED'}")
    print(f"  Added    : {match['added']}")
    print(f"\n  Scores:")
    for subj, score in match["scores"].items():
        bar  = "█" * int((score or 0) // 5)
        disp = f"{score:.1f}" if score is not None else "N/A"
        flag = " ✗" if score is not None and score < PASSING_MARK else ""
        print(f"    {subj:<14} {disp:>6}  {bar}{flag}")
    print(f"  {'='*45}")


# ---------------------------------------------------------------------------
# Charts
# ---------------------------------------------------------------------------

def chart_grade_distribution(students: list[dict]) -> str | None:
    if not students:
        print("\n  No data.")
        return None

    gwas   = [s["gwa"] for s in students]
    bins   = [0, 60, 70, 75, 80, 85, 90, 95, 101]
    labels = ["<60", "60-69", "70-74", "75-79", "80-84", "85-89", "90-94", "95-100"]
    counts = [0] * len(labels)
    for g in gwas:
        for i in range(len(bins) - 1):
            if bins[i] <= g < bins[i + 1]:
                counts[i] += 1
                break

    bar_colors = ["#ef5350" if l in ("<60", "60-69", "70-74") else "#4CAF50" for l in labels]

    fig, ax = plt.subplots(figsize=(9, 4))
    bars = ax.bar(labels, counts, color=bar_colors, zorder=3, width=0.6)
    ax.bar_label(bars, padding=3, fontsize=9)
    ax.set_title("Grade Distribution", fontsize=13, fontweight="bold")
    ax.set_xlabel("GWA Range")
    ax.set_ylabel("Number of Students")
    ax.grid(axis="y", linestyle="--", alpha=0.4, zorder=0)
    ax.spines[["top", "right"]].set_visible(False)

    pass_patch = mpatches.Patch(color="#4CAF50", label="Passing (≥75)")
    fail_patch = mpatches.Patch(color="#ef5350", label="Failing (<75)")
    ax.legend(handles=[pass_patch, fail_patch], fontsize=9)

    plt.tight_layout()
    fname = "chart_distribution.png"
    plt.savefig(fname, dpi=150)
    plt.show()
    plt.close()
    print(f"  ✔ Saved → {fname}")
    return fname


def chart_top_students(students: list[dict], top_n: int = 10) -> str | None:
    if not students:
        return None
    rs    = ranked(students)[:top_n]
    names = [s["name"].split()[0] for s in rs]
    gwas  = [s["gwa"] for s in rs]

    fig, ax = plt.subplots(figsize=(9, 4))
    bars = ax.barh(names[::-1], gwas[::-1], color="#4FC3F7", zorder=3)
    ax.bar_label(bars, fmt="%.2f", padding=3, fontsize=9)
    ax.set_xlim(0, 105)
    ax.axvline(PASSING_MARK, color="#ef5350", linestyle="--", linewidth=1.2, label=f"Passing ({PASSING_MARK})")
    ax.set_title(f"Top {min(top_n, len(students))} Students by GWA", fontsize=13, fontweight="bold")
    ax.set_xlabel("GWA")
    ax.legend(fontsize=9)
    ax.grid(axis="x", linestyle="--", alpha=0.4, zorder=0)
    ax.spines[["top", "right"]].set_visible(False)

    plt.tight_layout()
    fname = "chart_top_students.png"
    plt.savefig(fname, dpi=150)
    plt.show()
    plt.close()
    print(f"  ✔ Saved → {fname}")
    return fname


def chart_subject_averages(students: list[dict]) -> str | None:
    if not students:
        return None

    avgs = {}
    for subj in SUBJECTS:
        scores = [s["scores"].get(subj) for s in students if s["scores"].get(subj) is not None]
        avgs[subj] = round(sum(scores) / len(scores), 2) if scores else 0

    subjs  = list(avgs.keys())
    values = list(avgs.values())
    bar_colors = ["#ef5350" if v < PASSING_MARK else "#81C784" for v in values]

    fig, ax = plt.subplots(figsize=(9, 4))
    bars = ax.bar(subjs, values, color=bar_colors, zorder=3, width=0.55)
    ax.bar_label(bars, fmt="%.1f", padding=3, fontsize=9)
    ax.axhline(PASSING_MARK, color="#ef5350", linestyle="--", linewidth=1.2, label=f"Passing ({PASSING_MARK})")
    ax.set_ylim(0, 110)
    ax.set_title("Average Score per Subject", fontsize=13, fontweight="bold")
    ax.set_ylabel("Average Score")
    ax.legend(fontsize=9)
    ax.grid(axis="y", linestyle="--", alpha=0.4, zorder=0)
    ax.spines[["top", "right"]].set_visible(False)
    plt.xticks(rotation=20, ha="right")

    plt.tight_layout()
    fname = "chart_subjects.png"
    plt.savefig(fname, dpi=150)
    plt.show()
    plt.close()
    print(f"  ✔ Saved → {fname}")
    return fname


def chart_pass_fail(students: list[dict]) -> str | None:
    if not students:
        return None

    passed_n = sum(1 for s in students if s["passed"])
    failed_n = len(students) - passed_n

    fig, ax = plt.subplots(figsize=(5, 5))
    ax.pie(
        [passed_n, failed_n],
        labels=[f"Passed ({passed_n})", f"Failed ({failed_n})"],
        colors=["#81C784", "#ef5350"],
        autopct="%1.1f%%",
        startangle=90,
        pctdistance=0.8,
    )
    ax.set_title("Pass / Fail Rate", fontsize=13, fontweight="bold")

    plt.tight_layout()
    fname = "chart_passfail.png"
    plt.savefig(fname, dpi=150)
    plt.show()
    plt.close()
    print(f"  ✔ Saved → {fname}")
    return fname


def generate_all_charts(students: list[dict]) -> dict:
    print("\n  Generating charts…")
    return {
        "distribution": chart_grade_distribution(students),
        "top_students": chart_top_students(students),
        "subjects":     chart_subject_averages(students),
        "passfail":     chart_pass_fail(students),
    }


# ---------------------------------------------------------------------------
# PDF Export
# ---------------------------------------------------------------------------

def export_pdf(students: list[dict]) -> None:
    if not students:
        print("\n  No students to export.")
        return

    charts  = generate_all_charts(students)
    rs      = ranked(students)
    fname   = f"class_report_{datetime.now().strftime('%Y%m%d_%H%M%S')}.pdf"

    doc    = SimpleDocTemplate(fname, pagesize=A4,
                               leftMargin=2*cm, rightMargin=2*cm,
                               topMargin=2*cm, bottomMargin=2*cm)
    styles = getSampleStyleSheet()
    story  = []

    # ---- Custom styles ----
    title_style = ParagraphStyle("title", parent=styles["Title"],
                                 fontSize=22, textColor=colors.HexColor("#1a1a2e"),
                                 spaceAfter=4, alignment=TA_CENTER)
    sub_style   = ParagraphStyle("sub", parent=styles["Normal"],
                                 fontSize=10, textColor=colors.grey,
                                 alignment=TA_CENTER, spaceAfter=2)
    h2_style    = ParagraphStyle("h2", parent=styles["Heading2"],
                                 fontSize=13, textColor=colors.HexColor("#1a1a2e"),
                                 spaceBefore=14, spaceAfter=6)
    normal      = styles["Normal"]

    # ---- Header ----
    story.append(Paragraph("Class Grade Report", title_style))
    story.append(Paragraph(f"Generated: {datetime.now().strftime('%B %d, %Y %I:%M %p')}", sub_style))
    story.append(HRFlowable(width="100%", thickness=2,
                             color=colors.HexColor("#4FC3F7"), spaceAfter=12))

    # ---- Summary stats ----
    passed_n  = sum(1 for s in students if s["passed"])
    avg_gwa   = round(sum(s["gwa"] for s in students) / len(students), 2)
    top_s     = rs[0]

    stat_data = [
        ["Total Students", "Passed", "Failed", "Class Avg GWA", "Top Student"],
        [
            str(len(students)),
            str(passed_n),
            str(len(students) - passed_n),
            str(avg_gwa),
            f"{top_s['name']} ({top_s['gwa']})",
        ],
    ]
    stat_table = Table(stat_data, colWidths=[3.2*cm]*5)
    stat_table.setStyle(TableStyle([
        ("BACKGROUND",  (0, 0), (-1, 0), colors.HexColor("#1a1a2e")),
        ("TEXTCOLOR",   (0, 0), (-1, 0), colors.white),
        ("FONTNAME",    (0, 0), (-1, 0), "Helvetica-Bold"),
        ("FONTSIZE",    (0, 0), (-1, 0), 9),
        ("BACKGROUND",  (0, 1), (-1, 1), colors.HexColor("#f0f4ff")),
        ("FONTNAME",    (0, 1), (-1, 1), "Helvetica-Bold"),
        ("FONTSIZE",    (0, 1), (-1, 1), 10),
        ("ALIGN",       (0, 0), (-1, -1), "CENTER"),
        ("VALIGN",      (0, 0), (-1, -1), "MIDDLE"),
        ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.HexColor("#f0f4ff")]),
        ("GRID",        (0, 0), (-1, -1), 0.5, colors.HexColor("#cccccc")),
        ("TOPPADDING",  (0, 0), (-1, -1), 8),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 8),
    ]))
    story.append(stat_table)
    story.append(Spacer(1, 16))

    # ---- Charts (2x2 grid) ----
    story.append(Paragraph("Visual Summary", h2_style))
    chart_pairs = [
        (charts["distribution"], charts["passfail"]),
        (charts["top_students"], charts["subjects"]),
    ]
    for left_path, right_path in chart_pairs:
        row = []
        for path in [left_path, right_path]:
            if path and os.path.exists(path):
                row.append(Image(path, width=8*cm, height=4*cm))
            else:
                row.append(Paragraph("Chart unavailable", normal))
        t = Table([row], colWidths=[8.5*cm, 8.5*cm])
        t.setStyle(TableStyle([("ALIGN", (0,0), (-1,-1), "CENTER"),
                                ("VALIGN", (0,0), (-1,-1), "MIDDLE")]))
        story.append(t)
        story.append(Spacer(1, 8))

    story.append(PageBreak())

    # ---- Full class roster ----
    story.append(Paragraph("Class Roster", h2_style))
    story.append(HRFlowable(width="100%", thickness=1,
                             color=colors.HexColor("#cccccc"), spaceAfter=8))

    header = ["Rank", "Name", "GWA", "Grade", "Status", "Remark"]
    rows   = [header]
    for s in rs:
        rows.append([
            f"#{s['rank']}",
            s["name"],
            f"{s['gwa']:.2f}",
            s["letter"],
            "PASSED" if s["passed"] else "FAILED",
            s["remark"],
        ])

    col_widths = [1.5*cm, 5*cm, 2.2*cm, 2*cm, 2.5*cm, 4*cm]
    roster_table = Table(rows, colWidths=col_widths, repeatRows=1)
    roster_table.setStyle(TableStyle([
        ("BACKGROUND",     (0, 0), (-1, 0), colors.HexColor("#1a1a2e")),
        ("TEXTCOLOR",      (0, 0), (-1, 0), colors.white),
        ("FONTNAME",       (0, 0), (-1, 0), "Helvetica-Bold"),
        ("FONTSIZE",       (0, 0), (-1, -1), 9),
        ("ALIGN",          (0, 0), (-1, -1), "CENTER"),
        ("VALIGN",         (0, 0), (-1, -1), "MIDDLE"),
        ("ROWBACKGROUNDS", (0, 1), (-1, -1),
         [colors.white, colors.HexColor("#f5f5f5")]),
        ("GRID",           (0, 0), (-1, -1), 0.4, colors.HexColor("#dddddd")),
        ("TOPPADDING",     (0, 0), (-1, -1), 5),
        ("BOTTOMPADDING",  (0, 0), (-1, -1), 5),
        # Color FAILED rows
        *[("TEXTCOLOR", (4, i+1), (4, i+1),
           colors.HexColor("#ef5350") if not rs[i]["passed"] else colors.HexColor("#4CAF50"))
          for i in range(len(rs))],
        *[("FONTNAME", (4, i+1), (4, i+1), "Helvetica-Bold") for i in range(len(rs))],
    ]))
    story.append(roster_table)
    story.append(Spacer(1, 20))

    # ---- Per-student score breakdown ----
    story.append(Paragraph("Individual Score Breakdown", h2_style))
    story.append(HRFlowable(width="100%", thickness=1,
                             color=colors.HexColor("#cccccc"), spaceAfter=10))

    subj_header = ["Student"] + SUBJECTS + ["GWA", "Grade"]
    score_rows  = [subj_header]
    for s in rs:
        row = [s["name"]]
        for subj in SUBJECTS:
            sc = s["scores"].get(subj)
            row.append(f"{sc:.1f}" if sc is not None else "—")
        row += [f"{s['gwa']:.2f}", s["letter"]]
        score_rows.append(row)

    n_cols     = len(subj_header)
    col_w      = [3.8*cm] + [1.8*cm] * len(SUBJECTS) + [1.8*cm, 1.5*cm]
    score_table = Table(score_rows, colWidths=col_w, repeatRows=1)
    score_table.setStyle(TableStyle([
        ("BACKGROUND",     (0, 0), (-1, 0), colors.HexColor("#1a1a2e")),
        ("TEXTCOLOR",      (0, 0), (-1, 0), colors.white),
        ("FONTNAME",       (0, 0), (-1, 0), "Helvetica-Bold"),
        ("FONTSIZE",       (0, 0), (-1, -1), 8),
        ("ALIGN",          (0, 0), (-1, -1), "CENTER"),
        ("ALIGN",          (0, 1), (0, -1), "LEFT"),
        ("VALIGN",         (0, 0), (-1, -1), "MIDDLE"),
        ("ROWBACKGROUNDS", (0, 1), (-1, -1),
         [colors.white, colors.HexColor("#f5f5f5")]),
        ("GRID",           (0, 0), (-1, -1), 0.4, colors.HexColor("#dddddd")),
        ("TOPPADDING",     (0, 0), (-1, -1), 4),
        ("BOTTOMPADDING",  (0, 0), (-1, -1), 4),
    ]))
    story.append(score_table)

    # ---- Footer note ----
    story.append(Spacer(1, 20))
    story.append(HRFlowable(width="100%", thickness=1,
                             color=colors.HexColor("#cccccc"), spaceAfter=6))
    story.append(Paragraph(
        f"Passing mark: {PASSING_MARK} | Report generated by Student Grade Dashboard",
        ParagraphStyle("footer", parent=normal, fontSize=8,
                       textColor=colors.grey, alignment=TA_CENTER)
    ))

    doc.build(story)
    print(f"\n  ✔ PDF exported → {fname}")

    # Cleanup chart PNGs
    for path in charts.values():
        if path and os.path.exists(path):
            os.remove(path)


# ---------------------------------------------------------------------------
# Export to CSV
# ---------------------------------------------------------------------------

def export_csv(students: list[dict]) -> None:
    if not students:
        print("\n  No students to export.")
        return
    rs    = ranked(students)
    fname = f"class_grades_{datetime.now().strftime('%Y%m%d_%H%M%S')}.csv"
    fields = ["rank", "id", "name", "gwa", "letter", "remark", "passed"] + SUBJECTS
    with open(fname, "w", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=fields)
        writer.writeheader()
        for s in rs:
            row = {k: s.get(k, "") for k in ["rank", "id", "name", "gwa", "letter", "remark", "passed"]}
            for subj in SUBJECTS:
                row[subj] = s["scores"].get(subj, "")
            writer.writerow(row)
    print(f"  ✔ CSV exported → {fname}")


# ---------------------------------------------------------------------------
# Menu
# ---------------------------------------------------------------------------

def main():
    print("\n" + "=" * 55)
    print("  🎓 Student Grade Dashboard")
    print("=" * 55)

    while True:
        students = load_students()
        passed_n = sum(1 for s in students if s["passed"])
        avg      = round(sum(s["gwa"] for s in students) / len(students), 2) if students else 0
        print(f"\n  [{len(students)} students | Passed: {passed_n} | Class avg: {avg}]")

        print("\n  MENU")
        print("  1.  Add student")
        print("  2.  View all students (ranked)")
        print("  3.  View student detail")
        print("  4.  Edit student scores")
        print("  5.  Delete student")
        print("  ─────────────────────────")
        print("  6.  Chart — Grade distribution")
        print("  7.  Chart — Top students")
        print("  8.  Chart — Subject averages")
        print("  9.  Chart — Pass / Fail rate")
        print("  ─────────────────────────")
        print("  10. Export PDF class report")
        print("  11. Export CSV")
        print("  0.  Exit")

        choice = input("\n  Your choice: ").strip()

        if   choice == "1":  add_student(students)
        elif choice == "2":  view_all(students)
        elif choice == "3":  view_student_detail(students)
        elif choice == "4":  edit_student(students)
        elif choice == "5":  delete_student(students)
        elif choice == "6":  chart_grade_distribution(students)
        elif choice == "7":  chart_top_students(students)
        elif choice == "8":  chart_subject_averages(students)
        elif choice == "9":  chart_pass_fail(students)
        elif choice == "10": export_pdf(students)
        elif choice == "11": export_csv(students)
        elif choice == "0":
            print("\n  Goodbye! 👋\n")
            break
        else:
            print("  [!] Invalid choice, try again.")


if __name__ == "__main__":
    main()