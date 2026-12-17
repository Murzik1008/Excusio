import os
import json
from gigachat import GigaChat
from gigachat.models import Chat, Messages, MessagesRole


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
        model="GigaChat-2-Pro",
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
    client = _get_client()
    prompt = f"""Ты — помощник студента. Перепиши причину пропуска занятия в официально-деловом стиле, сохранив смысл и факты.

Черновик студента:
{cause}

Верни ответ строго в формате JSON:
{{"text": "стилизованная причина"}}"""
    return _chat_json(client, prompt)["text"]


def improve_actions(actions: str) -> str:
    client = _get_client()
    prompt = f"""Ты — помощник студента. Перепиши описание того, что студент предпримет для восстановления пропущенного материала, в официально-деловом стиле, сохранив смысл.

Черновик студента:
{actions}

Верни ответ строго в формате JSON:
{{"text": "стилизованные действия"}}"""
    return _chat_json(client, prompt)["text"]
