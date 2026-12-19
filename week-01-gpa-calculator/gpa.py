"""GPA and CGPA calculator for the command line.

Reads your courses from a CSV file, works out your semester GPA,
updates your CGPA, and tells you what GPA you need next semester
to reach a target CGPA.
"""

import argparse
import csv
import sys
from pathlib import Path

DEFAULT_SCALE = Path(__file__).with_name("grade_scale.csv")


def load_scale(path):
    """Return a dict that maps a letter grade to its grade points."""
    scale = {}
    with open(path, newline="", encoding="utf-8") as file:
        for row in csv.DictReader(file):
            grade = row["grade"].strip().upper()
            scale[grade] = float(row["points"])
    if not scale:
        raise ValueError(f"No grades found in {path}")
    return scale


def load_courses(path):
    """Return a list of (course, credit_hours, grade) tuples from a CSV file."""
    courses = []
    with open(path, newline="", encoding="utf-8") as file:
        for line_number, row in enumerate(csv.DictReader(file), start=2):
            try:
                credits = float(row["credits"])
            except (KeyError, TypeError, ValueError):
                raise ValueError(f"Line {line_number}: credits must be a number")
            if credits <= 0:
                raise ValueError(f"Line {line_number}: credits must be more than 0")
            courses.append((row["course"].strip(), credits, row["grade"].strip().upper()))
    if not courses:
        raise ValueError(f"No courses found in {path}")
    return courses


def semester_gpa(courses, scale):
    """Credit-weighted average of grade points for one semester."""
    total_points = 0.0
    total_credits = 0.0
    for course, credits, grade in courses:
        if grade not in scale:
            raise ValueError(f"Unknown grade '{grade}' for {course}")
        total_points += scale[grade] * credits
        total_credits += credits
    return total_points / total_credits


def cumulative_gpa(old_cgpa, old_credits, new_gpa, new_credits):
    """Combine an existing CGPA with a new semester's GPA."""
    if old_credits < 0 or new_credits <= 0:
        raise ValueError("Credit hours must be positive")
    total = old_cgpa * old_credits + new_gpa * new_credits
    return total / (old_credits + new_credits)


def gpa_needed(cgpa, credits, target, next_credits):
    """GPA needed next semester to reach the target CGPA.

    The answer can be above 4.0 (target out of reach this semester)
    or below 0.0 (target already safe).
    """
    if next_credits <= 0:
        raise ValueError("Next semester's credit hours must be more than 0")
    return (target * (credits + next_credits) - cgpa * credits) / next_credits


def main(argv=None):
    parser = argparse.ArgumentParser(description="Work out your GPA and CGPA.")
    parser.add_argument("courses", help="CSV file with course, credits and grade columns")
    parser.add_argument("--scale", default=DEFAULT_SCALE, help="CSV file with grade and points columns")
    parser.add_argument("--prev-cgpa", type=float, help="your CGPA before this semester")
    parser.add_argument("--prev-credits", type=float, help="credit hours behind that CGPA")
    parser.add_argument("--target", type=float, help="the CGPA you are aiming for")
    parser.add_argument("--next-credits", type=float, help="credit hours you will take next semester")
    args = parser.parse_args(argv)

    try:
        scale = load_scale(args.scale)
        courses = load_courses(args.courses)
        gpa = semester_gpa(courses, scale)
    except (OSError, ValueError) as error:
        sys.exit(f"Error: {error}")

    credits = sum(c for _, c, _ in courses)
    width = max(len(name) for name, _, _ in courses)
    for name, course_credits, grade in courses:
        print(f"{name:<{width}}  {course_credits:>4g} cr  {grade:<2}  {scale[grade]:.2f}")
    print(f"\nSemester GPA: {gpa:.2f} ({credits:g} credit hours)")

    cgpa, total_credits = gpa, credits
    if args.prev_cgpa is not None and args.prev_credits:
        cgpa = cumulative_gpa(args.prev_cgpa, args.prev_credits, gpa, credits)
        total_credits = args.prev_credits + credits
        print(f"CGPA: {cgpa:.2f} ({total_credits:g} credit hours)")

    if args.target is not None and args.next_credits:
        needed = gpa_needed(cgpa, total_credits, args.target, args.next_credits)
        top = max(scale.values())
        if needed > top:
            print(f"A {args.target:.2f} CGPA is out of reach next semester (you'd need {needed:.2f}).")
        elif needed <= 0:
            print(f"You stay at {args.target:.2f} or above whatever you get next semester.")
        else:
            print(f"To reach a {args.target:.2f} CGPA, you need a {needed:.2f} GPA next semester.")


if __name__ == "__main__":
    main()
