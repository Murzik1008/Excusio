import logging
import os
import json
from gigachat import GigaChat
from gigachat.models import Chat, Messages, MessagesRole

logger = logging.getLogger(__name__)


def _get_client() -> GigaChat:
    credentials = os.getenv("GIGACHAT_CREDENTIALS")
    if not credentials:
        logger.error("GIGACHAT_CREDENTIALS не задан в .env")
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
    logger.info("AI-стилизация причины запрошена")
    try:
        client = _get_client()
        prompt = f"""Ты — студент, который пишет объяснительную записку в деканат.
Перепиши причину пропуска занятия в официально-деловом стиле, сохранив смысл и факты.
Текст должен быть написан от первого лица (я, мне, мной). Не упоминай себя как «студента» или «студентку».

Черновик:
{cause}

Верни ответ строго в формате JSON:
{{"text": "стилизованная причина"}}"""
        result = _chat_json(client, prompt)["text"]
        logger.info("AI-стилизация причины завершена")
        return result
    except Exception as e:
        logger.error("GigaChat недоступен (improve_cause): %s", e)
        raise


def improve_actions(actions: str) -> str:
    logger.info("AI-стилизация действий запрошена")
    try:
        client = _get_client()
        prompt = f"""Ты — студент, который пишет объяснительную записку в деканат.
Перепиши описание того, что ты предпримешь для восстановления пропущенного материала, в официально-деловом стиле, сохранив смысл.
Текст должен быть написан от первого лица (я, мне, мной). Используй форму, как будто ты сам обязуешься что-то сделать (например: «Обязуюсь...», «Я изучил...», «Я оформлю...»).
Не пиши от третьего лица и не используй слова «студент», «студентка».

Черновик:
{actions}

Верни ответ строго в формате JSON:
{{"text": "стилизованные действия"}}"""
        result = _chat_json(client, prompt)["text"]
        logger.info("AI-стилизация действий завершена")
        return result
    except Exception as e:
        logger.error("GigaChat недоступен (improve_actions): %s", e)
        raise
