"""
Тесты IPC API (bridge).
СИНХРОННЫЕ тесты, так как Api внутри использует asyncio.run().
"""

from datetime import date

import pytest

from app.api.bridge import Api
from app.composition import Application


class TestApi:
    """Тесты IPC API (синхронные)."""

    def test_create_and_get_student(self, app: Application):
        api = Api(app.create_uow)
        result = api.create_student({"full_name": "Иванов Иван", "group_name": "ИТ-21"})

        assert result["id"] is not None
        assert result["full_name"] == "Иванов Иван"

        fetched = api.get_student(result["id"])
        assert fetched["id"] == result["id"]

    def test_get_students_list(self, app: Application):
        api = Api(app.create_uow)
        api.create_student({"full_name": "Студент 1", "group_name": "ИТ-21"})
        api.create_student({"full_name": "Студент 2", "group_name": "ИТ-22"})

        students = api.get_students()
        assert len(students) == 2

    def test_create_and_get_subject(self, app: Application):
        api = Api(app.create_uow)
        result = api.create_subject({"title": "Математика"})

        assert result["id"] is not None
        assert result["title"] == "Математика"

    def test_create_grade(self, app: Application):
        api = Api(app.create_uow)
        student = api.create_student({"full_name": "Студент", "group_name": "ИТ-21"})
        subject = api.create_subject({"title": "Предмет"})

        grade = api.create_grade(
            {
                "student_id": student["id"],
                "subject_id": subject["id"],
                "score": 85.5,
                "assigned_date": "2025-01-15",
            }
        )

        assert grade["id"] is not None
        assert grade["score"] == 85.5
        assert grade["student_name"] == "Студент"
        assert grade["subject_title"] == "Предмет"

    def test_get_student_average(self, app: Application):
        api = Api(app.create_uow)
        student = api.create_student({"full_name": "Студент", "group_name": "ИТ-21"})
        subject = api.create_subject({"title": "Предмет"})

        for score in [80.0, 90.0, 100.0]:
            api.create_grade(
                {
                    "student_id": student["id"],
                    "subject_id": subject["id"],
                    "score": score,
                    "assigned_date": "2025-01-15",
                }
            )

        avg = api.get_student_average(student["id"])
        assert avg["average_score"] == 90.0

    def test_generate_report(self, app: Application):
        api = Api(app.create_uow)
        student1 = api.create_student({"full_name": "Студент 1", "group_name": "ИТ-21"})
        student2 = api.create_student({"full_name": "Студент 2", "group_name": "ИТ-21"})
        subject = api.create_subject({"title": "Предмет"})

        api.create_grade(
            {
                "student_id": student1["id"],
                "subject_id": subject["id"],
                "score": 80.0,
                "assigned_date": "2025-01-15",
            }
        )
        api.create_grade(
            {
                "student_id": student2["id"],
                "subject_id": subject["id"],
                "score": 90.0,
                "assigned_date": "2025-01-15",
            }
        )

        report = api.generate_report("ИТ-21")
        assert report["group_name"] == "ИТ-21"
        assert len(report["student_averages"]) == 2
        assert report["group_average"] == 85.0
