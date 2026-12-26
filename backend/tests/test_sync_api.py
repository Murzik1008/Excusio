from unittest.mock import MagicMock
import httpx
import pytest
from fastapi.testclient import TestClient

from main import app
from database import get_db
from schemas.ExternalAbsenceItem import ExternalAbsenceItem

client = TestClient(app)


class TestSyncApi:
    # TC_SYNC_01: ручная синхронизация в мок-режиме
    def test_manual_sync_mocks_success(self, monkeypatch):
        db = MagicMock()
        # при проверке дубликатов записей нет -> все добавляются
        db.query.return_value.filter.return_value.first.return_value = None
        app.dependency_overrides[get_db] = lambda: db

        # включаем мок-режим для get_skip
        monkeypatch.setattr("routers.get_skip.use_mocks", lambda: True)
        # чтобы не зависеть от размера MOCK_ABSENCES — можно подменить
        monkeypatch.setattr(
            "routers.get_skip.MOCK_ABSENCES",
            [{"student_id": 5, "pari_id": 4}, {"student_id": 6, "pari_id": 3}],
        )

        resp = client.post("/sync/manual")
        assert resp.status_code == 200
        body = resp.json()
        assert body["details"]["added"] == 2
        db.commit.assert_called_once()

        app.dependency_overrides.clear()

    # TC_SYNC_01 (повторный запуск — идемпотентность)
    def test_manual_sync_idempotent(self, monkeypatch):
        db = MagicMock()
        # все записи уже существуют -> added = 0
        db.query.return_value.filter.return_value.first.return_value = object()
        app.dependency_overrides[get_db] = lambda: db
        monkeypatch.setattr("routers.get_skip.use_mocks", lambda: True)
        monkeypatch.setattr(
            "routers.get_skip.MOCK_ABSENCES",
            [{"student_id": 5, "pari_id": 4}],
        )

        resp = client.post("/sync/manual")
        assert resp.status_code == 200
        assert resp.json()["details"]["added"] == 0

        app.dependency_overrides.clear()

    # TC_SYNC_N01: Attendance недоступен (реальный режим, таймаут/сеть)
    def test_manual_sync_attendance_unavailable(self, monkeypatch):
        db = MagicMock()
        app.dependency_overrides[get_db] = lambda: db

        monkeypatch.setattr("routers.get_skip.use_mocks", lambda: False)

        def raise_error(*args, **kwargs):
            raise httpx.RequestError("timeout")

        monkeypatch.setattr("routers.get_skip.httpx.get", raise_error)

        resp = client.post("/sync/manual")
        # в текущем коде ошибка RequestError не перехвачена в эндпоинте,
        # поэтому FastAPI вернёт 500 (или 503, если добавить обработку).
        # Проверяем, что приложение не «упало» и вернуло 5xx.
        assert resp.status_code in (500, 503)

        app.dependency_overrides.clear()
