import pytest

from gpa import cumulative_gpa, gpa_needed, load_courses, load_scale, semester_gpa

SCALE = {"A": 4.0, "B": 3.0, "C": 2.0, "F": 0.0}


def test_semester_gpa_weights_by_credits():
    courses = [("Java", 4, "A"), ("English", 2, "C")]
    assert semester_gpa(courses, SCALE) == pytest.approx((16 + 4) / 6)


def test_semester_gpa_rejects_unknown_grade():
    with pytest.raises(ValueError):
        semester_gpa([("Java", 3, "Z")], SCALE)


def test_cumulative_gpa():
    assert cumulative_gpa(3.0, 18, 4.0, 18) == pytest.approx(3.5)


def test_gpa_needed():
    # 3.0 over 18 credits, aiming for 3.5 over 36 credits -> need 4.0
    assert gpa_needed(3.0, 18, 3.5, 18) == pytest.approx(4.0)


def test_gpa_needed_can_be_out_of_reach():
    assert gpa_needed(2.0, 30, 3.5, 15) > 4.0


def test_load_files(tmp_path):
    scale_file = tmp_path / "scale.csv"
    scale_file.write_text("grade,points\nA,4\nb,3\n")
    courses_file = tmp_path / "courses.csv"
    courses_file.write_text("course,credits,grade\nJava,4,a\nCalculus,3,B\n")
    scale = load_scale(scale_file)
    courses = load_courses(courses_file)
    assert scale == {"A": 4.0, "B": 3.0}
    assert courses == [("Java", 4.0, "A"), ("Calculus", 3.0, "B")]


def test_load_courses_rejects_bad_credits(tmp_path):
    courses_file = tmp_path / "courses.csv"
    courses_file.write_text("course,credits,grade\nJava,four,A\n")
    with pytest.raises(ValueError):
        load_courses(courses_file)
