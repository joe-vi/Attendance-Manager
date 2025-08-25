# 76 - Attendance and Leave Management System

## Overview
Prototype 76 is a Python 2 based attendance and leave management system designed for students of Rajagiri School of Engineering and Technology (RSET) under Kerala Technical University (KTU). This program helps students track their attendance, calculate leaves available, and plan future leaves while ensuring they maintain the minimum required 75% attendance to be eligible for semester exams.

## Features
- Display the student's class timetable.
- Show detailed attendance logs for each subject.
- Calculate the number of leaves available per subject considering safe attendance limits.
- Plan future leaves to maintain safe attendance percentage.
- Display the number of classes required to attend to regain 75% attendance if below threshold.
- Update timetable for new semesters.

## Problem Statement
Many KTU students find it difficult to keep track of their attendance and safe leave limits, which are crucial for exam eligibility. This program addresses that problem by providing an easy-to-use system for attendance monitoring and leave planning.

## System Overview
The program uses web scraping to verify student credentials and scrape attendance and timetable data from the Rajagiri/KTU portal. It then processes this data locally to provide user-friendly displays and planning tools.

### Major Functions:
1. Display timetable.
2. Display student attendance log.
3. Show number of leaves available per subject.
4. Plan leaves to maintain attendance above 75%.
5. Show classes required to attend for students below attendance threshold.
6. Update timetable for a new semester.

## Installation
This project requires Python 2.x and the following libraries:
- `requests`
- `beautifulsoup4`
- `lxml`
- `tabulate`

Install dependencies with pip:
