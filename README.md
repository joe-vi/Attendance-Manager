# Attendance and Leave Management System

**Prototype 76** — Python 3

An attendance and leave management tool for students of
**Rajagiri School of Engineering and Technology (RSET)** under
**Kerala Technical University (KTU)**.

---

## Features

| # | Feature |
|---|---------|
| 1 | View your class timetable |
| 2 | Detailed attendance log per subject |
| 3 | Leaves available — safe limit and KTU (75%) limit |
| 4 | Leave planner — project attendance impact of future absences |
| 5 | Pick-up log — classes required to recover 75% attendance |
| 6 | New-semester reset |

---

## Problem Statement

KTU students must maintain a minimum of **75% attendance** per subject to be
eligible to sit semester exams.  Tracking this manually across multiple
subjects and planning leaves ahead of time is error-prone.  This tool
automates the process by scraping live data from the student portal and
performing all calculations locally.

---

## Requirements

- **Python 3.8+**
- See `requirements.txt` for library dependencies

---

## Installation

```bash
# 1. Clone the repository
git clone <repo-url>
cd Attendance-Manager

# 2. (Recommended) Create a virtual environment
python3 -m venv .venv
source .venv/bin/activate   # Windows: .venv\Scripts\activate

# 3. Install dependencies
pip install -r requirements.txt
```

---

## Usage

```bash
python3 attendance_manager.py
```

You will be prompted for your RSET portal **User ID** and **Password**.
On first run you will also select your class code and set a personal
safe-attendance limit (must be above 75%).

---

## Project Structure

```
Attendance-Manager/
├── attendance_manager.py   # Main application
├── requirements.txt        # Python dependencies
└── README.md               # This file
```

User-profile data is stored as `<UserID>.txt` and shared timetable data as
`<ClassCode>.txt` in the working directory.

---

## Notes

- Credentials are used only to authenticate against the RSET portal and are
  **not** transmitted elsewhere.
- The safe-attendance limit is stored in plain text in the local profile file.
  Do not use this tool on a shared or public machine.
- The leave planner calculates projections from **tomorrow** onwards.
