from unittest.mock import MagicMock
from fastapi.testclient import TestClient

from main import app
from auth.deps import get_current_student

client = TestClient(app)


class TestAiApi:
    # TC_AI_01: стилизация причины
    def test_improve_cause_success(self, monkeypatch):
        app.dependency_overrides[get_current_student] = lambda: {"sub": "5", "role": "student"}
        monkeypatch.setattr("routers.ai.improve_cause", lambda text: "Я отсутствовал по причине болезни")

        resp = client.post("/student/explanations/improve-cause", json={"text": "Болел"})
        assert resp.status_code == 200
        assert "Я отсутствовал" in resp.json()["text"]

        app.dependency_overrides.clear()

    # TC_AI_02: стилизация действий
    def test_improve_actions_success(self, monkeypatch):
        app.dependency_overrides[get_current_student] = lambda: {"sub": "5", "role": "student"}
        monkeypatch.setattr("routers.ai.improve_actions", lambda text: "Я обязуюсь оформить конспекты")

        resp = client.post("/student/explanations/improve-actions", json={"text": "Напишу лекции"})
        assert resp.status_code == 200
        assert "обязуюсь" in resp.json()["text"].lower()

        app.dependency_overrides.clear()

    # TC_AI_N01: GigaChat недоступен -> 503
    def test_improve_cause_gigachat_error(self, monkeypatch):
        app.dependency_overrides[get_current_student] = lambda: {"sub": "5", "role": "student"}

        def boom(text):
            raise Exception("GigaChat unavailable")

        monkeypatch.setattr("routers.ai.improve_cause", boom)
        resp = client.post("/student/explanations/improve-cause", json={"text": "Болел"})
        assert resp.status_code == 503

        app.dependency_overrides.clear()
