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
    prompt = f"""Ты — студент, который пишет объяснительную записку в деканат.
Перепиши причину пропуска занятия в официально-деловом стиле, строго сохранив исходный смысл.

Жёсткие правила:
1. Не добавляй никаких новых фактов, дат, периодов, шаблонов и пропусков (типа «с ___ по ___»). Если в черновике нет дат — в ответе их тоже быть не должно.
2. Не усиливай формулировки. «Болел» — это «болел» / «по причине болезни», а не «временная нетрудоспособность».
3. Не используй шаблонные фразы с пропусками (______).
4. Пиши от первого лица («Я болел...», «Я отсутствовал...»).
5. Верни ровно один короткий вариант текста, без пояснений.

Черновик:
{cause}

Верни ответ строго в формате JSON:
{{"text": "стилизованная причина"}}"""
    return _chat_json(client, prompt)["text"]


def improve_actions(actions: str) -> str:
    client = _get_client()
    prompt = f"""Ты — студент, который пишет объяснительную записку в деканат.
Перепиши описание того, что ты предпримешь для восстановления пропущенного материала, в официально-деловом стиле, строго сохранив исходный смысл.

Обязательные правила:
1. Не добавляй новые действия и не усиливай формулировки. Если студент написал «напишу лекции» — так и оставь «напишу лекции» / «оформлю конспекты», не придумывай «самостоятельный разбор» и т.п.
2. Пиши от первого лица («Я напишу...», «Обязуюсь...»).
3. Сохрани смысл ровно так, как его описал студент.

Черновик:
{actions}

Верни ответ строго в формате JSON:
{{"text": "стилизованные действия"}}"""
    return _chat_json(client, prompt)["text"]
