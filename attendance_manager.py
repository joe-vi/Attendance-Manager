"""
Attendance and Leave Management System
Prototype 76 - Python 3

Designed for students of Rajagiri School of Engineering and Technology (RSET)
under Kerala Technical University (KTU).

Helps students track attendance, calculate available leaves, and plan future
leaves while maintaining the minimum required 75% attendance threshold.
"""

import os
import socket
import requests
from bs4 import BeautifulSoup
from tabulate import tabulate
from datetime import datetime, date, timedelta


# ---------------------------------------------------------------------------
# Constants
# ---------------------------------------------------------------------------

PORTAL_BASE_URL = "https://www.rajagiritech.ac.in/stud"
VERIFY_URL = f"{PORTAL_BASE_URL}/parent/varify.asp"
HOME_URL = f"{PORTAL_BASE_URL}/KTU/Parent/Home.asp"
LEAVE_URL = f"{PORTAL_BASE_URL}/KTU/Parent/Leave.asp"

KTU_ATTENDANCE_THRESHOLD = 75.0
WEEKDAYS = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday"]
ALL_DAYS = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"]
PERIODS_PER_DAY = 7
DATE_FORMAT = "%d/%m/%Y"


# ---------------------------------------------------------------------------
# Utility helpers
# ---------------------------------------------------------------------------

def clear_screen() -> None:
    """Clear the terminal screen in a cross-platform way."""
    os.system("cls" if os.name == "nt" else "clear")


def check_internet() -> None:
    """Verify internet connectivity; exit with a message if unavailable."""
    try:
        host = socket.gethostbyname("www.google.com")
        conn = socket.create_connection((host, 80), timeout=10)
        conn.close()
    except (socket.error, socket.timeout):
        print("\n\n\t\tNo internet connection. Please try again later.")
        raise SystemExit(1)


def prompt(message: str) -> str:
    """Read a non-empty string from stdin, stripping surrounding whitespace."""
    while True:
        value = input(message).strip()
        if value:
            return value


def confirm(message: str) -> bool:
    """Ask a Y/N question and return True for 'Y', False for 'N'."""
    while True:
        answer = input(message).strip().upper()
        if answer == "Y":
            return True
        if answer == "N":
            return False


# ---------------------------------------------------------------------------
# Date helpers
# ---------------------------------------------------------------------------

def find_day(date_str: str) -> str:
    """Return the weekday name for a date string in DD/MM/YYYY format."""
    return datetime.strptime(date_str, DATE_FORMAT).strftime("%A")


def days_between(date_str1: str, date_str2: str) -> int:
    """Return the absolute number of days between two DD/MM/YYYY date strings."""
    d1 = datetime.strptime(date_str1, DATE_FORMAT)
    d2 = datetime.strptime(date_str2, DATE_FORMAT)
    return abs((d2 - d1).days)


def days_from_today(date_str: str) -> int:
    """Return the number of days from today to a future DD/MM/YYYY date."""
    parts = date_str.split("/")
    # Reconstruct as YYYY/MM/DD for parsing
    reversed_str = f"{parts[2]}/{parts[1]}/{parts[0]}"
    target = datetime.strptime(reversed_str, "%Y/%m/%d")
    today = datetime.combine(date.today(), datetime.min.time())
    count = 0
    current = today
    while str(current) != str(target):
        current += timedelta(days=1)
        count += 1
    return count


def validate_future_date(date_str: str) -> bool:
    """Return True if date_str is a valid DD/MM/YYYY date that is not in the past."""
    try:
        parsed = datetime.strptime(date_str, DATE_FORMAT).date()
        if parsed < date.today():
            print("Please enter an upcoming date.")
            return False
        return True
    except ValueError:
        print("Invalid date format. Use DD/MM/YYYY.")
        return False


# ---------------------------------------------------------------------------
# File helpers
# ---------------------------------------------------------------------------

def count_lines(filepath: str) -> int:
    """Return the number of lines in a file, or 0 if the file does not exist."""
    try:
        with open(filepath, "r") as fh:
            return sum(1 for _ in fh)
    except FileNotFoundError:
        return 0


def read_lines(filepath: str) -> list:
    """Return all lines from a file as a list, or [] if the file does not exist."""
    try:
        with open(filepath, "r") as fh:
            return fh.readlines()
    except FileNotFoundError:
        return []


# ---------------------------------------------------------------------------
# User & auth
# ---------------------------------------------------------------------------

def register_new_user(user_id: str, password: str) -> tuple:
    """
    Register a new user by scraping their class code from the portal,
    then persist the user profile to disk.

    Returns (user_id, password, class_code).
    """
    check_internet()
    clear_screen()

    today_year = date.today().year
    payload = {"user": user_id, "pass": password}

    with requests.Session() as session:
        session.post(VERIFY_URL, data=payload)
        home_resp = session.get(HOME_URL)
        leave_resp = session.get(LEAVE_URL)

    # Extract student name
    home_soup = BeautifulSoup(home_resp.text, "lxml")
    strong_tags = [tag.text for tag in home_soup.find_all("strong")]
    name = str(strong_tags[0]) if strong_tags else "Student"
    print(f"\n\t\t\tWelcome, {name}, to Attendance Manager 76.")

    clear_screen()

    # Build class-code choices
    leave_soup = BeautifulSoup(leave_resp.text, "lxml")
    options = [opt.text for opt in leave_soup.find_all("option")]

    print("\n\nSelect your class code:\n")
    for idx, option in enumerate(options, start=1):
        print(f"  {idx}: {option}")

    choice = -1
    while choice < 1 or choice > len(options):
        try:
            choice = int(prompt("\nEnter your option: "))
        except ValueError:
            pass

    class_code = str(options[choice - 1])

    if confirm("\nSave profile? (Y/N): "):
        safe_limit = ""
        while not (safe_limit.isdigit() and 75 < int(safe_limit) <= 100):
            safe_limit = prompt("\nEnter a safe attendance limit (>75, <=100): ")

        with open(f"{user_id}.txt", "w") as fh:
            fh.write(f"{user_id}\n")
            fh.write(f"{class_code}\n")
            fh.write(f"{safe_limit}\n")

        return (user_id, password, class_code)

    return login()


def load_or_register_user(user_id: str, password: str) -> tuple:
    """
    Load an existing user profile from disk or register a new one if the
    profile is incomplete.

    Returns (user_id, password, class_code).
    """
    lines = read_lines(f"{user_id}.txt")

    if len(lines) < 8:
        return register_new_user(user_id, password)

    # Second line holds the class code (strip newline)
    class_code = lines[1].rstrip("\n")
    return (user_id, password, class_code)


def login() -> tuple:
    """
    Present an interactive login prompt.  Retries on wrong credentials.

    Returns (user_id, password, class_code).
    """
    wrong_credentials = False

    while True:
        clear_screen()

        if wrong_credentials:
            print("\n\n\t\tIncorrect User ID or Password.")

        user_id = prompt("\n\n\n\n\t\tUser ID  : ").upper()
        password = prompt("\n\t\tPassword : ")

        if not confirm("\n\t\tConfirm (Y/N): "):
            continue

        check_internet()
        payload = {"user": user_id, "pass": password}

        with requests.Session() as session:
            response = session.post(VERIFY_URL, data=payload)

        if response.url == HOME_URL:
            break

        wrong_credentials = True

    return load_or_register_user(user_id, password)


# ---------------------------------------------------------------------------
# Timetable
# ---------------------------------------------------------------------------

def enter_timetable(
    user_id: str,
    class_code: str,
    subject_names: list,
    subject_codes: list,
    days_to_fill: list = None,
    existing_table: dict = None,
) -> dict:
    """
    Interactively collect a timetable from the user.

    Args:
        user_id:        Student's user ID.
        class_code:     Class code for shared timetable file.
        subject_names:  List of full subject names.
        subject_codes:  Corresponding list of subject codes.
        days_to_fill:   0-based indices of weekdays to (re)fill; defaults to all 5.
        existing_table: Previously entered data to preserve for unchanged days.

    Returns a dict mapping day-index (0–4) → list of 7 subject codes.
    """
    if days_to_fill is None:
        days_to_fill = list(range(5))
    if existing_table is None:
        existing_table = {}

    clear_screen()
    print("Enter Time Table:\n(Enter the subject code for each period)\n")

    for day_idx in days_to_fill:
        print(f"\n\n{WEEKDAYS[day_idx]}:")
        print()
        for name, code in zip(subject_names, subject_codes):
            print(f"  {name} = {code}")
        print()

        periods = []
        for period in range(1, PERIODS_PER_DAY + 1):
            while True:
                code = prompt(f"  Period {period}: ").upper()
                if code in subject_codes:
                    periods.append(code)
                    break
                print("  Invalid subject code. Try again.")

        existing_table[day_idx] = periods

    clear_screen()
    _display_timetable_dict(existing_table)

    if confirm("\n\nConfirm timetable? (Y/N): "):
        _write_timetable(user_id, class_code, existing_table)
    else:
        clear_screen()
        print()
        print("1. All days")
        for idx, day in enumerate(WEEKDAYS, start=2):
            print(f"{idx}. {day}")

        selected = []
        print("\nEnter option numbers to re-enter (one at a time):")
        while True:
            try:
                n = int(prompt("> "))
                if 1 <= n <= 6:
                    day_indices = list(range(5)) if n == 1 else [n - 2]
                    for d in day_indices:
                        if d not in selected:
                            selected.append(d)
                else:
                    print("Invalid input.")
            except ValueError:
                print("Invalid input.")

            if not confirm("\nAdd more days? (Y/N): "):
                break

        enter_timetable(user_id, class_code, subject_names, subject_codes, selected, existing_table)

    return existing_table


def _write_timetable(user_id: str, class_code: str, table: dict) -> None:
    """Append timetable rows to user and class-code files."""
    with open(f"{user_id}.txt", "a") as user_fh, open(f"{class_code}.txt", "a") as code_fh:
        for day_idx in range(5):
            row = ",".join(table[day_idx]) + "\n"
            user_fh.write(row)
            code_fh.write(row)


def _display_timetable_dict(table: dict) -> None:
    """Print a formatted timetable from a day-indexed dict."""
    print("\n\nTime Table:")
    print("----------\n")
    # Build period-indexed structure for tabulate (periods as columns)
    display = {"Day/Period": WEEKDAYS}
    for period in range(1, PERIODS_PER_DAY + 1):
        display[period] = [table[day][period - 1] for day in range(5)]
    print(tabulate(display, headers="keys", tablefmt="fancy_grid", stralign="center", numalign="center"))


def display_timetable(period_table: dict) -> None:
    """Print a formatted timetable from a period-indexed dict."""
    clear_screen()
    print("\n\nTime Table:")
    print("----------\n")
    display = {"Day/Period": WEEKDAYS}
    for period in range(1, PERIODS_PER_DAY + 1):
        display[period] = period_table[period - 1]
    print(tabulate(display, headers="keys", tablefmt="fancy_grid", stralign="center", numalign="center"))


# ---------------------------------------------------------------------------
# Scraping
# ---------------------------------------------------------------------------

def scrape_attendance(soup: BeautifulSoup, class_code: str, user_id: str) -> tuple:
    """
    Parse the attendance page HTML and return a tuple of attendance data.

    Returns (user_id, subject_names, subject_codes, total_classes, absent_classes).
    """
    clear_screen()

    # --- Extract subject names from <b> tags ---
    bold_texts = [tag.text for tag in soup.find_all("b")]
    idx = next((i for i, t in enumerate(bold_texts) if t == "Name"), None)
    if idx is None:
        raise ValueError("Could not locate 'Name' marker in attendance page.")
    idx += 1
    subject_names = []
    while idx < len(bold_texts) and bold_texts[idx] != "Date/Hours":
        subject_names.append(str(bold_texts[idx]))
        idx += 1

    # --- Extract per-subject data from <td> tags ---
    td_texts = [tag.text for tag in soup.find_all("td")]
    idx = next((i for i, t in enumerate(td_texts) if t == "Name"), None)
    if idx is None:
        raise ValueError("Could not locate 'Name' marker in table data.")
    idx += 1

    raw_entries = []
    while idx < len(td_texts) and td_texts[idx] != user_id:
        raw_entries.append(td_texts[idx])
        idx += 1

    # Strip the subject name prefix from each entry
    stripped = []
    for i, entry in enumerate(raw_entries):
        stripped.append(entry[len(subject_names[i]):])

    # Extract subject codes (text before the first '[')
    subject_codes = []
    for entry in stripped:
        code = ""
        for ch in entry:
            if ch == "[":
                break
            code += ch
        subject_codes.append(str(code))

    # Extract total classes (digits inside '[...]')
    total_classes = []
    for entry in stripped:
        inside_bracket = False
        bracket_content = ""
        for ch in entry:
            if ch == "[":
                inside_bracket = True
            if inside_bracket:
                bracket_content += ch
        digits = "".join(c for c in bracket_content if c.isdigit())
        total_classes.append(int(digits))

    # Extract absent-class counts from <strong> tags
    strong_texts = [tag.text for tag in soup.find_all("strong")]
    absent_classes = []
    for text in strong_texts:
        digits = "".join(c for c in str(text) if c.isdigit())
        absent_classes.append(int(digits))

    # --- Persist timetable if needed ---
    user_line_count = count_lines(f"{user_id}.txt")

    if user_line_count in (0, 3):
        # Check whether a shared class-code file already has timetable data
        code_lines = read_lines(f"{class_code}.txt")

        with open(f"{user_id}.txt", "a") as user_fh:
            if not code_lines:
                enter_timetable(user_id, class_code, subject_names, subject_codes)
            else:
                for line in code_lines:
                    user_fh.write(line)
                    user_fh.write("\n")

    return (user_id, subject_names, subject_codes, total_classes, absent_classes)


def scrape_absence_log(soup: BeautifulSoup) -> None:
    """Display the period-by-period absence log from the attendance page."""
    td_texts = [tag.text for tag in soup.find_all("td")]

    # Find the last occurrence of '7' to locate the start of the log
    start_idx = len(td_texts)
    for i in range(len(td_texts) - 1, -1, -1):
        if td_texts[i] == "7":
            start_idx = i
            break

    log_rows = td_texts[start_idx:]

    # Group into 8 columns (day + 7 periods)
    columns = {}
    for col in range(8):
        columns[col] = [log_rows[j] for j in range(col, len(log_rows), 8)]

    print()
    print(tabulate(
        columns,
        headers=["Day", "1", "2", "3", "4", "5", "6", "7"],
        tablefmt="fancy_grid",
        numalign="center",
        stralign="center",
    ))


# ---------------------------------------------------------------------------
# Display functions
# ---------------------------------------------------------------------------

def display_attendance_log(data: tuple, soup: BeautifulSoup) -> None:
    """Print a formatted attendance summary and the absence log."""
    clear_screen()
    print("\n\nAttendance Log:")
    print("--------------\n")

    subject_names, subject_codes, total_classes, absent_classes = data[0], data[1], data[2], data[3]

    columns = {
        0: subject_names,
        1: subject_codes,
        2: total_classes,
        3: absent_classes,
        4: [],
    }
    for attended, total in zip(
        [t - a for t, a in zip(total_classes, absent_classes)], total_classes
    ):
        columns[4].append(f"{(attended / total * 100):.2f}")

    print(tabulate(
        columns,
        headers=["Subject", "Subject Code", "Total Classes", "Total Absent", "Percentage"],
        tablefmt="fancy_grid",
        numalign="left",
    ))
    scrape_absence_log(soup)


def display_leaves_available(data: tuple) -> None:
    """Print how many leaves are available per subject."""
    clear_screen()
    subject_names = data[0]
    subject_codes = data[1]
    total_classes = data[2]
    absent_classes = data[3]
    safe_limit = data[4]

    safe_leaves = []
    ktu_leaves = []
    percentages = []

    for total, absent in zip(total_classes, absent_classes):
        percentage = float((total - absent) * 100) / total
        percentages.append(f"{percentage:.2f}")
        safe_count = 0
        ktu_count = 0

        temp_total = total
        temp_absent = absent
        while True:
            temp_total += 1
            temp_absent += 1
            current_pct = float((temp_total - temp_absent) * 100) / temp_total
            if current_pct > safe_limit:
                safe_count = temp_absent - absent
                ktu_count = temp_absent - absent
            elif current_pct > KTU_ATTENDANCE_THRESHOLD:
                ktu_count = temp_absent - absent
            else:
                break

        safe_leaves.append(safe_count)
        ktu_leaves.append(ktu_count)

    print("\n\nLeaves Available:")
    print("-----------------\n")
    for name, code in zip(subject_names, subject_codes):
        print(f"  {name} = {code}")
    print()

    columns = {
        0: subject_codes,
        1: total_classes,
        2: absent_classes,
        3: percentages,
        4: safe_leaves,
        5: ktu_leaves,
    }
    print(tabulate(
        columns,
        headers=[
            "Subject Code",
            "Total Classes",
            "Total Absent",
            "Percentage",
            "Leaves Available (Safe)",
            "Leaves Available (KTU)",
        ],
        tablefmt="fancy_grid",
        numalign="left",
    ))


def display_pickup_log(data: tuple) -> None:
    """Print how many classes each subject needs to reach 75% attendance."""
    clear_screen()
    print("\n\nPick-Up Log:")
    print("------------\n")

    subject_names = data[0]
    subject_codes = data[1]
    total_classes = data[2]
    absent_classes = data[3]

    columns = {0: [], 1: [], 2: [], 3: [], 4: [], 5: []}
    for name, code, total, absent in zip(subject_names, subject_codes, total_classes, absent_classes):
        percentage = float((total - absent) * 100.0) / total
        required = 0
        while percentage <= KTU_ATTENDANCE_THRESHOLD:
            required += 1
            percentage = float(((total + required) - absent) * 100.0) / (total + required)

        columns[0].append(name)
        columns[1].append(code)
        columns[2].append(total)
        columns[3].append(absent)
        columns[4].append(f"{float((total - absent) * 100.0) / total:.2f}")
        columns[5].append(required)

    print(tabulate(
        columns,
        headers=["Subject", "Subject Code", "Total Classes", "Total Absent", "Percentage", "Classes Required"],
        tablefmt="fancy_grid",
        numalign="left",
    ))


# ---------------------------------------------------------------------------
# Leave planner
# ---------------------------------------------------------------------------

def plan_leaves(data: tuple, day_table: dict) -> None:
    """
    Interactively collect planned leave dates and compute projected attendance.

    Args:
        data:      (subject_names, subject_codes, total_classes, absent_classes, safe_limit)
        day_table: day_table[day_idx] = list of 7 subject codes for that day.
    """
    clear_screen()
    subject_names = data[0]
    subject_codes = data[1]
    total_classes = data[2]
    absent_classes = data[3]

    # --- Collect leave dates ---
    leave_dates = []
    print("\n\nEnter planned leave dates:")
    print("--------------------------\n")
    while True:
        date_str = prompt("Enter date (DD/MM/YYYY): ")
        if len(date_str) == 10 and validate_future_date(date_str):
            if date_str not in leave_dates:
                leave_dates.append(date_str)
        else:
            print("Invalid date entry.")

        if not confirm("\nAdd another date? (Y/N): "):
            break

    leave_dates.sort()
    leave_days = [find_day(d) for d in leave_dates]

    # --- Build subject-per-day-per-period count ---
    # periods_per_day[day_name][subject_code] = count of periods that week day
    periods_per_day = {day: {} for day in WEEKDAYS}
    for day_idx, day_name in enumerate(WEEKDAYS):
        for code in subject_codes:
            periods_per_day[day_name][code] = day_table[day_idx].count(code)

    # Build subject details dict: {idx: [code, total, absent]}
    subject_detail = {
        i: [subject_codes[i], total_classes[i], absent_classes[i]]
        for i in range(len(subject_codes))
    }
    # Append current percentage
    for i in range(len(subject_codes)):
        total = subject_detail[i][1]
        absent = subject_detail[i][2]
        subject_detail[i].append(f"{(total - absent) / total * 100:.2f}")

    # --- Count teaching days between first and last leave date ---
    date_range_days = days_between(leave_dates[0], leave_dates[-1]) + 1
    teaching_days_in_range = {day: 0 for day in WEEKDAYS}
    start_day_name = find_day(leave_dates[0])
    z = ALL_DAYS.index(start_day_name)
    for _ in range(date_range_days):
        if ALL_DAYS[z] in WEEKDAYS:
            teaching_days_in_range[ALL_DAYS[z]] += 1
        z = (z + 1) % 7

    # --- Projected total classes after the leave period ---
    for i in range(len(subject_codes)):
        extra = sum(
            periods_per_day[day][subject_codes[i]] * teaching_days_in_range[day]
            for day in WEEKDAYS
        )
        subject_detail[i].append(total_classes[i] + extra)  # index 4: projected total

    # --- Count absences on actual leave days ---
    absence_per_day = {day: 0 for day in WEEKDAYS}
    for day_name in leave_days:
        absence_per_day[day_name] += 1

    for i in range(len(subject_codes)):
        extra_absent = sum(
            periods_per_day[day][subject_codes[i]] * absence_per_day[day]
            for day in WEEKDAYS
        )
        subject_detail[i].append(absent_classes[i] + extra_absent)  # index 5: projected absent

    # --- Count classes from today until the first leave date ---
    days_until_leave = days_from_today(leave_dates[0])
    teaching_days_before = {day: 0 for day in WEEKDAYS}
    today_name = date.today().strftime("%A")
    z = ALL_DAYS.index(today_name)
    for _ in range(days_until_leave):
        if ALL_DAYS[z] in WEEKDAYS:
            teaching_days_before[ALL_DAYS[z]] += 1
        z = (z + 1) % 7

    for i in range(len(subject_codes)):
        extra = sum(
            periods_per_day[day][subject_codes[i]] * teaching_days_before[day]
            for day in WEEKDAYS
        )
        subject_detail[i][4] = total_classes[i] + extra  # update projected total

    # --- Append projected percentage ---
    for i in range(len(subject_codes)):
        projected_total = subject_detail[i][4]
        projected_absent = subject_detail[i][5]
        pct = (projected_total - projected_absent) / projected_total * 100
        subject_detail[i].append(f"{pct:.2f}")

    # --- Display results ---
    columns = {col: [subject_detail[row][col] for row in range(len(subject_codes))] for col in range(7)}
    print()
    for code, name in zip(subject_codes, subject_names):
        print(f"  {code} = {name}")
    print()
    print(tabulate(
        columns,
        headers=[
            "Subject Code",
            "Total Classes (Cur.)",
            "Total Absent (Cur.)",
            "Percentage (Cur.)",
            "Total Classes (Proj.)",
            "Total Absent (Proj.)",
            "Percentage (Proj.)",
        ],
        tablefmt="fancy_grid",
        numalign="left",
    ))
    print("\n** The projected log is calculated from tomorrow onwards.")


# ---------------------------------------------------------------------------
# Semester reset
# ---------------------------------------------------------------------------

def reset_semester(user_id: str) -> None:
    """Wipe user timetable/attendance data to start a fresh semester."""
    with open(f"{user_id}.txt", "w"):
        pass


# ---------------------------------------------------------------------------
# Main
# ---------------------------------------------------------------------------

def main() -> None:
    """Application entry point: login loop and main menu."""
    while True:
        # --- Authentication ---
        credentials = login()
        user_id, password, class_code = credentials

        # --- Fetch attendance data ---
        payload = {"user": user_id, "pass": password}
        check_internet()

        with requests.Session() as session:
            session.post(VERIFY_URL, data=payload)
            session.get(LEAVE_URL)
            attendance_resp = session.get(f"{LEAVE_URL}?code={class_code}")

        soup = BeautifulSoup(attendance_resp.text, "lxml")
        scrape_result = scrape_attendance(soup, class_code, user_id)

        user_id = scrape_result[0]
        subject_names = scrape_result[1]
        subject_codes = scrape_result[2]
        total_classes = scrape_result[3]
        absent_classes = scrape_result[4]

        # --- Load timetable from user file ---
        day_table: dict = {}     # day_idx → list of 7 subject codes
        period_table: dict = {}  # period_idx → list of 5 day values

        lines = read_lines(f"{user_id}.txt")
        safe_limit = KTU_ATTENDANCE_THRESHOLD
        row_idx = 0

        for line_num, line in enumerate(lines):
            if line_num == 2:
                digits = "".join(c for c in line if c.isdigit())
                safe_limit = int(digits)
            elif line_num >= 3:
                parts = line.split(",")
                day_table[row_idx] = [parts[i] for i in range(PERIODS_PER_DAY)]
                row_idx += 1

        for period in range(PERIODS_PER_DAY):
            period_table[period] = [day_table[day][period] for day in range(5)]

        # --- Main menu loop ---
        session_data = (subject_names, subject_codes, total_classes, absent_classes, safe_limit)
        exit_app = False

        while True:
            print("\n\n")
            print("  1. Time Table")
            print("  2. Attendance Log")
            print("  3. Leaves Available")
            print("  4. Leave Planner")
            print("  5. Classes Required to Keep Up")
            print("  6. New Semester")
            print("  7. Exit")

            try:
                choice = int(prompt("\nEnter your option: "))
            except ValueError:
                print("\n\nInvalid entry.")
                continue

            if choice == 1:
                display_timetable(period_table)
            elif choice == 2:
                display_attendance_log(session_data, soup)
            elif choice == 3:
                display_leaves_available(session_data)
            elif choice == 4:
                plan_leaves(session_data, day_table)
            elif choice == 5:
                display_pickup_log(session_data)
            elif choice == 6:
                reset_semester(user_id)
                break
            elif choice == 7:
                exit_app = True
                break
            else:
                print("\n\nInvalid entry.")

        if exit_app:
            break


if __name__ == "__main__":
    main()
