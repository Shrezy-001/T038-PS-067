import unittest

from engine.models import Assignment
from engine.ordering_heuristic import order_courses
from engine.constraint_checker import ConstraintChecker
from engine.validator import DataValidator
from engine.hall_allocator import HallAllocator


class CourseOrderingTests(unittest.TestCase):
    def test_orders_by_enrolment_then_credits_then_code(self):
        courses = [
            {"course_code": "B", "enrolment_count": "20", "credits": "3"},
            {"course_code": "C", "enrolment_count": "20", "credits": "4"},
            {"course_code": "A", "enrolment_count": "20", "credits": "4"},
            {"course_code": "D", "enrolment_count": "30", "credits": "2"},
        ]
        self.assertEqual(
            [c["course_code"] for c in order_courses(courses)],
            ["D", "A", "C", "B"],
        )


class ValidationTests(unittest.TestCase):
    def test_rejects_duplicate_ids_and_invalid_duration(self):
        data = {
            "courses": [
                {"course_code": "C1", "exam_duration_hours": "4"},
                {"course_code": "C1", "exam_duration_hours": "2"},
            ],
            "students": [{"student_id": "S1"}],
            "halls": [{"hall_id": "H1", "capacity": "10"}],
            "invigilators": [{"invigilator_id": "I1"}],
            "enrolments": [],
            "exam_window": [{"date": "2026-12-01", "session": "FN"}],
            "course_by_code": {"C1": {}},
            "student_by_id": {"S1": {}},
        }
        result = DataValidator().validate(data)
        self.assertFalse(result["valid"])
        self.assertTrue(any("duplicate course_code" in e for e in result["errors"]))
        self.assertTrue(any("duration must be 2 or 3" in e for e in result["errors"]))


class ConstraintTests(unittest.TestCase):
    def test_rejects_same_student_same_session_clash(self):
        data = {
            "course_students": {"C1": ["S1"], "C2": ["S1"]},
            "student_by_id": {"S1": {"backlog_consent": "NO"}},
            "course_by_code": {
                "C1": {"course_code": "C1", "programme": "BTECH", "semester": "5", "credits": "3"},
                "C2": {"course_code": "C2", "programme": "BTECH", "semester": "5", "credits": "3"},
            },
        }
        checker = ConstraintChecker(data)
        first = Assignment("C1", "2026-12-01", "FN", 3, ["S1"])
        checker.register(data["course_by_code"]["C1"], first.date, first.session)
        ok, _, reason = checker.can_assign(
            data["course_by_code"]["C2"], "2026-12-01", "FN", [first]
        )
        self.assertFalse(ok)
        self.assertIn("session clash", reason)


class HallAllocationTests(unittest.TestCase):
    def test_allocates_compatible_course_to_available_hall(self):
        data = {
            "courses": [],
            "course_by_code": {
                "C1": {"department": "CSE"},
            },
            "student_by_id": {},
            "halls": [{
                "hall_id": "H1", "capacity": "40", "rows": "5",
                "columns": "8", "floor": "GROUND", "building": "A",
            }],
            "exam_window": [],
        }
        assignment = Assignment("C1", "2026-12-01", "FN", 3,
                                [f"S{i}" for i in range(1, 21)])
        allocator = HallAllocator(data)
        result = allocator.allocate([assignment])
        self.assertEqual(len(result), 1)
        self.assertEqual(result[0].hall_id, "H1")
        self.assertEqual(result[0].courses, ["C1"])
        self.assertEqual(allocator.violations, [])


if __name__ == "__main__":
    unittest.main()
