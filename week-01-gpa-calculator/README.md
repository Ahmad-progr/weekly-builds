# Week 1: GPA and CGPA calculator

My first semester just ended, so the first build is a small command-line tool that answers three questions:

1. What is my GPA for this semester?
2. What does that do to my CGPA?
3. What GPA do I need next semester to reach the CGPA I want?

Written in Python, in the style of the CS50P final project: a `main` function, small functions that do one job each, and tests with pytest.

## How to run it

You need Python 3.10 or newer.

```bash
cd week-01-gpa-calculator
python gpa.py example_courses.csv
```

Add your earlier CGPA, and a target if you want one:

```bash
python gpa.py example_courses.csv --prev-cgpa 3.2 --prev-credits 17 --target 3.4 --next-credits 18
```

Output:

```
Intro to Programming     4 cr  A-  3.67
Calculus I               3 cr  B+  3.33
Physics                  3 cr  B   3.00
English Composition      3 cr  A   4.00
Discrete Maths           3 cr  A-  3.67

Semester GPA: 3.54 (16 credit hours)
CGPA: 3.37 (33 credit hours)
To reach a 3.40 CGPA, you need a 3.46 GPA next semester.
```

## Your own courses

Make a CSV file like `example_courses.csv`:

```
course,credits,grade
Intro to Programming,4,A-
Calculus I,3,B+
```

## Grade scale

`grade_scale.csv` holds a common 4.0 scale (A = 4.00, A- = 3.67, B+ = 3.33 and so on). Universities differ, so check your own university's scale and edit the file, or pass a different one with `--scale my_scale.csv`.

## Options

| Option | What it does |
| --- | --- |
| `--prev-cgpa` | Your CGPA before this semester |
| `--prev-credits` | Credit hours behind that CGPA |
| `--target` | The CGPA you are aiming for |
| `--next-credits` | Credit hours you will take next semester |
| `--scale` | A different grade scale CSV |

## Tests

```bash
pip install -r requirements.txt
pytest
```

## How it works

- `semester_gpa` multiplies each grade's points by the course's credit hours, adds them up and divides by total credit hours.
- `cumulative_gpa` does the same across your old CGPA and the new semester.
- `gpa_needed` works backwards: target CGPA times all credit hours, minus the points you already have, divided by next semester's credit hours. If the answer is above 4.0, the target can't be reached in one semester.
