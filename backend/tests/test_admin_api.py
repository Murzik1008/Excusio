from unittest.mock import MagicMock
from fastapi.testclient import TestClient

from main import app
from database import get_db
from auth.deps import get_current_head
from models.Explanatory import Explanatory, ExplanationStatus
from models.Head_of_department import HeadOfDepartment

client = TestClient(app)


def _submitted(id_=1):
    return Explanatory(
        id=id_, id_student=5, id_pari=4,
        status=ExplanationStatus.SUBMITTED,
        cause="Болел", actions="Напишу",
    )


class TestAdminApi:
    # TC_HEAD_01: зав видит сгруппированные объяснительные
    def test_admin_list_success(self, monkeypatch):
        db = MagicMock()
        db.query.return_value.filter.return_value.all.return_value = [_submitted(1)]
        app.dependency_overrides[get_db] = lambda: db
        app.dependency_overrides[get_current_head] = lambda: HeadOfDepartment(
                id=1, login="admin", name="Админ")
        monkeypatch.setattr("routers.admin_explanations.use_mocks", lambda: True)

        resp = client.get("/admin/explanations")
        assert resp.status_code == 200
        groups = resp.json()
        assert isinstance(groups, list)

        app.dependency_overrides.clear()

    # TC_HEAD_02: принятие (ACCEPTED + is_respect)
    def test_check_accept(self):
        db = MagicMock()
        exp = _submitted(1)
        db.query.return_value.filter.return_value.first.return_value = exp
        app.dependency_overrides[get_db] = lambda: db
        app.dependency_overrides[get_current_head] = lambda: HeadOfDepartment(
                id=1, login="admin", name="Админ")

        resp = client.patch("/admin/explanations/1/check", json={"is_respect": True})
        assert resp.status_code == 200
        assert resp.json()["new_status"] == "ACCEPTED"
        assert resp.json()["is_respect"] is True

        app.dependency_overrides.clear()

    # TC_HEAD_03: отклонение (REJECTED)
    def test_check_reject(self):
        db = MagicMock()
        exp = _submitted(1)
        db.query.return_value.filter.return_value.first.return_value = exp
        app.dependency_overrides[get_db] = lambda: db
        app.dependency_overrides[get_current_head] = lambda: HeadOfDepartment(
                id=1, login="admin", name="Админ")

        resp = client.patch("/admin/explanations/1/check", json={"is_respect": False})
        assert resp.status_code == 200
        assert resp.json()["new_status"] == "REJECTED"

        app.dependency_overrides.clear()

    # TC_HEAD_N01: повторная проверка (уже ACCEPTED) -> 400
    def test_check_already_checked(self):
        db = MagicMock()
        exp = _submitted(1)
        exp.status = ExplanationStatus.ACCEPTED
        db.query.return_value.filter.return_value.first.return_value = exp
        app.dependency_overrides[get_db] = lambda: db
        app.dependency_overrides[get_current_head] = lambda: HeadOfDepartment(
                id=1, login="admin", name="Админ")

        resp = client.patch("/admin/explanations/1/check", json={"is_respect": True})
        assert resp.status_code == 400

        app.dependency_overrides.clear()

    # TC_ACCESS_N01: студент не может вызвать админский эндпоинт
    def test_student_cannot_access_admin(self):
        app.dependency_overrides[get_current_head] = lambda: (_ for _ in ()).throw(
            __import__("fastapi").HTTPException(status_code=403, detail="Требуются права")
        )
        resp = client.get("/admin/explanations")
        assert resp.status_code == 403
        app.dependency_overrides.clear()
