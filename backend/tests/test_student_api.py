import io
from unittest.mock import MagicMock
import pytest
from fastapi.testclient import TestClient

from main import app
from database import get_db
from auth.deps import get_current_student
from models.Explanatory import Explanatory, ExplanationStatus

client = TestClient(app)


def _draft(id_=1, student=5, pari=4):
    return Explanatory(id=id_, id_student=student, id_pari=pari, status=ExplanationStatus.DRAFT)


class TestStudentApi:
    # TC_STUDENT_01: студент видит свои прогулы
    def test_my_drafts_success(self, monkeypatch):
        db = MagicMock()
        db.query.return_value.filter.return_value.all.return_value = [_draft(1), _draft(2, pari=14)]
        app.dependency_overrides[get_db] = lambda: db
        app.dependency_overrides[get_current_student] = lambda: {"sub": "5", "role": "student"}
        monkeypatch.setattr("routers.student_explanations.use_mocks", lambda: True)

        resp = client.get("/student/explanations/my-drafts")
        assert resp.status_code == 200
        data = resp.json()
        assert len(data) == 2
        assert data[0]["id_pari"] == 4

        app.dependency_overrides.clear()

    # TC_STUDENT_02: отправка объяснительной с файлом
    def test_submit_group_success(self, monkeypatch):
        db = MagicMock()
        db.query.return_value.filter.return_value.all.return_value = [_draft(1), _draft(2)]
        app.dependency_overrides[get_db] = lambda: db
        app.dependency_overrides[get_current_student] = lambda: {"sub": "5", "role": "student"}

        files = {"file": ("scan.png", io.BytesIO(b"fake"), "image/png")}
        data = {"explanatory_ids": "1,2", "cause": "Болел", "actions": "Напишу лекции"}
        resp = client.patch("/student/explanations/submit-group", data=data, files=files)
        assert resp.status_code == 200
        assert resp.json()["updated_ids"] == [1, 2]

        app.dependency_overrides.clear()

    # TC_STUDENT_N01: пустые причина/действия (Pydantic вернёт 422)
    def test_submit_empty_fields(self):
        db = MagicMock()
        app.dependency_overrides[get_db] = lambda: db
        app.dependency_overrides[get_current_student] = lambda: {"sub": "5", "role": "student"}

        resp = client.patch(
            "/student/explanations/submit-group",
            data={"explanatory_ids": "1", "cause": "", "actions": ""},
        )
        # если поля обязательны через Form(...) — FastAPI вернёт 422
        assert resp.status_code in (400, 422)

        app.dependency_overrides.clear()

    # TC_STUDENT_N02: чужие объяснительные
    def test_submit_foreign(self):
        db = MagicMock()
        db.query.return_value.filter.return_value.all.return_value = []  # ничего не нашли
        app.dependency_overrides[get_db] = lambda: db
        app.dependency_overrides[get_current_student] = lambda: {"sub": "5", "role": "student"}

        resp = client.patch(
            "/student/explanations/submit-group",
            data={"explanatory_ids": "99", "cause": "Болел", "actions": "Напишу"},
        )
        assert resp.status_code == 400

        app.dependency_overrides.clear()
