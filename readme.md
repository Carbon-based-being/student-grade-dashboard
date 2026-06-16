# 🎓 Student Grade Dashboard

A Python terminal app for managing student grades. Automatically computes GWA, assigns letter grades, ranks students, generates 4 charts, and exports a professional multi-page **PDF class report**.

---

## Features

- 👤 **Add / Edit / Delete students** with scores per subject
- 📊 **Auto-computed GWA** and letter grade (A+ to F)
- 🏆 **Class rankings** sorted by GWA
- ✅ **Pass / Fail** detection (passing mark: 75)
- 📈 **4 charts** — grade distribution, top students, subject averages, pass/fail pie
- 📄 **PDF export** — professional multi-page report with charts, roster, and score breakdown
- 📁 **CSV export** — full class data as a spreadsheet
- 💾 **JSON persistence** — data saved locally between sessions

---

## Project Structure

```
grade-dashboard/
├── main.py            # Full application
├── requirements.txt   # Dependencies
├── students.json      # Auto-created — stores student data
└── README.md
```

---

## Getting Started

### 1. Clone the repository

```bash
git clone https://github.com/Eddereck-Arian/student-grade-dashboard.git
cd student-grade-dashboard
```

### 2. Install dependencies

```bash
pip install -r requirements.txt
```

### 3. Run the app

```bash
python main.py
```

---

## How to Use

| Option | Action |
|--------|--------|
| 1 | Add a new student and enter scores |
| 2 | View all students ranked by GWA |
| 3 | View detailed breakdown for one student |
| 4 | Edit a student's scores |
| 5 | Delete a student |
| 6 | 📊 Chart — grade distribution |
| 7 | 📊 Chart — top students |
| 8 | 📊 Chart — subject averages |
| 9 | 🥧 Chart — pass/fail rate |
| 10 | 📄 Export full PDF class report |
| 11 | 📁 Export CSV |
| 0 | Exit |

---

## Grading Scale

| GWA Range | Letter | Remark |
|-----------|--------|--------|
| 97 – 100 | A+ | Excellent |
| 93 – 96 | A | Excellent |
| 90 – 92 | A- | Excellent |
| 87 – 89 | B+ | Very Good |
| 83 – 86 | B | Very Good |
| 80 – 82 | B- | Good |
| 77 – 79 | C+ | Satisfactory |
| 73 – 76 | C | Satisfactory |
| 70 – 72 | C- | Needs Improvement |
| 0 – 69 | F | Failed |

---

## Sample Output

```
  [10 students | Passed: 8 | Class avg: 82.45]

  ================================================================================
  Rank  ID    Name                    GWA  Grade  Status    Remark
  --------------------------------------------------------------------------------
  #1    3     Ana Cruz              95.20  A      PASSED    Excellent
  #2    7     Sofia Mendoza         91.40  A-     PASSED    Excellent
  #3    1     Maria Santos          88.10  B+     PASSED    Very Good
  ...
  #10   6     Marco Ramos           67.30  F      FAILED    Failed
  ================================================================================
```

---

## Technologies Used

| Library | Purpose |
|---------|---------|
| `matplotlib` | Generating 4 types of charts |
| `reportlab` | Building the multi-page PDF report |
| `json` | Saving and loading student data |
| `csv` | Exporting grades as a spreadsheet |

---

## License

MIT — free to use and modify.
