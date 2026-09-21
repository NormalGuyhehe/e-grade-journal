"""
End-to-End сценарные тесты (СИНХРОННЫЕ).
Тестируют полные пользовательские истории через Api.
"""

import pytest
from app.composition import Application
from app.api.bridge import Api


class TestUserStories:
    @pytest.fixture
    def api(self, app: Application):
        return Api(app.create_uow)

    def test_student_completes_session(self, api):
        student = api.create_student(
            {"full_name": "Иванов Иван Иванович", "group_name": "ИТ-21"}
        )
        assert student["id"] > 0

        subjects = []
        for title in ["Математика", "Физика", "Программирование"]:
            subjects.append(api.create_subject({"title": title}))

        grades = [
            {"score": 90.0, "date": "2025-01-15"},
            {"score": 85.0, "date": "2025-01-16"},
            {"score": 95.0, "date": "2025-01-17"},
        ]
        for subj, grade in zip(subjects, grades):
            api.create_grade(
                {
                    "student_id": student["id"],
                    "subject_id": subj["id"],
                    "score": grade["score"],
                    "assigned_date": grade["date"],
                }
            )

        all_grades = api.get_grades(student_id=student["id"])
        assert len(all_grades) == 3

        report = api.generate_report("ИТ-21")
        assert report["group_average"] == 90.0

    def test_teacher_corrects_grade(self, api):
        student = api.create_student({"full_name": "Петров П.", "group_name": "ИТ-22"})
        subject = api.create_subject({"title": "Химия"})

        grade = api.create_grade(
            {
                "student_id": student["id"],
                "subject_id": subject["id"],
                "score": 50.0,
                "assigned_date": "2025-01-15",
            }
        )

        avg_before = api.get_student_average(student["id"])
        assert avg_before["average_score"] == 50.0

        api.delete_grade(grade["id"])
        api.create_grade(
            {
                "student_id": student["id"],
                "subject_id": subject["id"],
                "score": 95.0,
                "assigned_date": "2025-01-15",
            }
        )

        avg_after = api.get_student_average(student["id"])
        assert avg_after["average_score"] == 95.0

    def test_filter_grades_by_period(self, api):
        student = api.create_student({"full_name": "Сидоров С.", "group_name": "ИТ-23"})
        subject = api.create_subject({"title": "История"})

        api.create_grade(
            {
                "student_id": student["id"],
                "subject_id": subject["id"],
                "score": 80.0,
                "assigned_date": "2025-01-10",
            }
        )
        api.create_grade(
            {
                "student_id": student["id"],
                "subject_id": subject["id"],
                "score": 85.0,
                "assigned_date": "2025-01-20",
            }
        )
        api.create_grade(
            {
                "student_id": student["id"],
                "subject_id": subject["id"],
                "score": 90.0,
                "assigned_date": "2025-02-15",
            }
        )

        jan_grades = api.get_grades(date_from="2025-01-01", date_to="2025-01-31")
        assert len(jan_grades) == 2

        feb_grades = api.get_grades(date_from="2025-02-01", date_to="2025-02-28")
        assert len(feb_grades) == 1

        all_grades = api.get_grades()
        assert len(all_grades) == 3

    def test_export_report_for_dean(self, api):
        for i, name in enumerate(["Александров А.", "Борисов Б.", "Васильев В."], 1):
            student = api.create_student({"full_name": name, "group_name": "ИТ-24"})
            subjects = api.get_subjects()
            subject = (
                subjects[0] if subjects else api.create_subject({"title": "Предмет"})
            )
            api.create_grade(
                {
                    "student_id": student["id"],
                    "subject_id": subject["id"],
                    "score": 70.0 + i * 5,
                    "assigned_date": "2025-01-15",
                }
            )

        csv = api.export_report_csv("ИТ-24")
        assert "Отчет по группе" in csv
        assert "ИТ-24" in csv

    def test_cascade_delete_student_removes_grades(self, api):
        student = api.create_student(
            {"full_name": "Отчисляемый О.", "group_name": "ИТ-25"}
        )
        subject = api.create_subject({"title": "Базы данных"})

        for i in range(5):
            api.create_grade(
                {
                    "student_id": student["id"],
                    "subject_id": subject["id"],
                    "score": 80.0,
                    "assigned_date": f"2025-01-{10 + i:02d}",
                }
            )

        grades_before = api.get_grades(student_id=student["id"])
        assert len(grades_before) == 5

        api.delete_student(student["id"])

        grades_after = api.get_grades(student_id=student["id"])
        assert len(grades_after) == 0

    def test_validation_rejects_invalid_data(self, api):
        with pytest.raises(Exception):
            api.create_student({"full_name": "А", "group_name": "ИТ-21"})

        with pytest.raises(Exception):
            api.create_student({"full_name": "Иванов Иван", "group_name": ""})

        student = api.create_student(
            {"full_name": "Тестовый Т.", "group_name": "ИТ-21"}
        )
        subject = api.create_subject({"title": "Тест"})

        with pytest.raises(Exception):
            api.create_grade(
                {
                    "student_id": student["id"],
                    "subject_id": subject["id"],
                    "score": 150.0,
                    "assigned_date": "2025-01-15",
                }
            )

    def test_subject_analytics_across_groups(self, api):
        math = api.create_subject({"title": "Высшая математика"})
        physics = api.create_subject({"title": "Физика"})

        s1 = api.create_student({"full_name": "Студент 1", "group_name": "ИТ-21"})
        s2 = api.create_student({"full_name": "Студент 2", "group_name": "ИТ-22"})
        s3 = api.create_student({"full_name": "Студент 3", "group_name": "ИТ-21"})

        api.create_grade(
            {
                "student_id": s1["id"],
                "subject_id": math["id"],
                "score": 90.0,
                "assigned_date": "2025-01-15",
            }
        )
        api.create_grade(
            {
                "student_id": s2["id"],
                "subject_id": math["id"],
                "score": 80.0,
                "assigned_date": "2025-01-15",
            }
        )
        api.create_grade(
            {
                "student_id": s3["id"],
                "subject_id": math["id"],
                "score": 70.0,
                "assigned_date": "2025-01-15",
            }
        )

        api.create_grade(
            {
                "student_id": s1["id"],
                "subject_id": physics["id"],
                "score": 100.0,
                "assigned_date": "2025-01-15",
            }
        )

        avg = api.get_subject_average(math["id"])
        assert avg["average_score"] == 80.0
        assert avg["total_grades"] == 3
