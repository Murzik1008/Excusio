import os
import json
from gigachat import GigaChat
from gigachat.models import Chat, Messages, MessagesRole
from config import use_mocks
from mocks import MOCK_AI_CAUSE, MOCK_AI_ACTIONS


def _get_client() -> GigaChat:
    credentials = os.getenv("GIGACHAT_CREDENTIALS")
    if not credentials:
        raise ValueError("GIGACHAT_CREDENTIALS не задан в .env")
    return GigaChat(
        base_url="https://api.giga.chat/v1",
        credentials=credentials,
        scope="GIGACHAT_API_PERS",
        verify_ssl_certs=False,
    )


def _chat_json(client: GigaChat, prompt: str) -> dict:
    chat = Chat(
        model="GigaChat-2-Pro",  # или "GigaChat-2"
        messages=[Messages(role=MessagesRole.USER, content=prompt)],
        response_format={
            "type": "json_schema",
            "schema": {
                "type": "object",
                "properties": {"text": {"type": "string"}},
                "required": ["text"],
            },
            "strict": True,
        },
    )
    response = client.chat(chat)
    content = response.choices[0].message.content
    return json.loads(content)


def improve_cause(cause: str) -> str:
    if use_mocks():
        return MOCK_AI_CAUSE

    client = _get_client()
    prompt = f"""Ты — студент, который пишет объяснительную записку в деканат.
Перепиши причину пропуска занятия в официально-деловом стиле, сохранив смысл и факты.
Текст должен быть написан от первого лица (я, мне, мной). Не упоминай себя как «студента» или «студентку».

Черновик:
{cause}

Верни ответ строго в формате JSON:
{{"text": "стилизованная причина"}}"""
    return _chat_json(client, prompt)["text"]


def improve_actions(actions: str) -> str:
    if use_mocks():
        return MOCK_AI_ACTIONS

    client = _get_client()
    prompt = f"""Ты — студент, который пишет объяснительную записку в деканат.
Перепиши описание того, что ты предпримешь для восстановления пропущенного материала, в официально-деловом стиле, сохранив смысл.
Текст должен быть написан от первого лица (я, мне, мной). Используй форму, как будто ты сам обязуешься что-то сделать (например: «Обязуюсь...», «Я изучил...», «Я оформлю...»).
Не пиши от третьего лица и не используй слова «студент», «студентка».

Черновик:
{actions}

Верни ответ строго в формате JSON:
{{"text": "стилизованные действия"}}"""
    return _chat_json(client, prompt)["text"]
