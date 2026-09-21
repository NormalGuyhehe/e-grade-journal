"""Тесты Pydantic-схем: валидация входных данных."""

from datetime import date

import pytest
from pydantic import ValidationError

from app.schemas.student import StudentCreate, StudentUpdate
from app.schemas.subject import SubjectCreate
from app.schemas.grade import GradeCreate


class TestStudentCreate:
    def test_valid(self):
        s = StudentCreate(full_name="Иванов Иван", group_name="ИТ-21")
        assert s.full_name == "Иванов Иван"

    def test_name_too_short(self):
        with pytest.raises(ValidationError):
            StudentCreate(full_name="И", group_name="ИТ-21")

    def test_name_too_long(self):
        with pytest.raises(ValidationError):
            StudentCreate(full_name="A" * 151, group_name="ИТ-21")

    def test_group_empty(self):
        with pytest.raises(ValidationError):
            StudentCreate(full_name="Иванов Иван", group_name="")


class TestStudentUpdate:
    def test_partial_update(self):
        u = StudentUpdate(full_name="Новое Имя")
        assert u.full_name == "Новое Имя"
        assert u.group_name is None

    def test_empty_is_valid(self):
        u = StudentUpdate()
        assert u.full_name is None


class TestSubjectCreate:
    def test_valid(self):
        s = SubjectCreate(title="Математика")
        assert s.title == "Математика"

    def test_too_short(self):
        with pytest.raises(ValidationError):
            SubjectCreate(title="М")


class TestGradeCreate:
    def test_valid(self):
        g = GradeCreate(
            student_id=1,
            subject_id=1,
            score=85.5,
            assigned_date=date(2025, 1, 15),
        )
        assert g.score == 85.5

    def test_score_below_min(self):
        with pytest.raises(ValidationError):
            GradeCreate(
                student_id=1,
                subject_id=1,
                score=0.5,
                assigned_date=date(2025, 1, 15),
            )

    def test_score_above_max(self):
        with pytest.raises(ValidationError):
            GradeCreate(
                student_id=1,
                subject_id=1,
                score=101.0,
                assigned_date=date(2025, 1, 15),
            )

    def test_negative_student_id(self):
        with pytest.raises(ValidationError):
            GradeCreate(
                student_id=-1,
                subject_id=1,
                score=50.0,
                assigned_date=date(2025, 1, 15),
            )
