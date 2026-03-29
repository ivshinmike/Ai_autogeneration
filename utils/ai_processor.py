import json
import logging
import os

from dotenv import load_dotenv
from openai import OpenAI

load_dotenv()

logger = logging.getLogger("ai_processor")

SYSTEM_PROMPT = """Ты — аналитик клиентского сервиса. 
Тебе передаётся транскрибация диалога с клиентом.

Проанализируй диалог и верни результат СТРОГО в формате JSON (без markdown-обёрток):
{
  "client_name": "Имя клиента (если упомянуто, иначе 'Не указано')",
  "topic": "Тема обращения (кратко)",
  "main_request": "Суть запроса клиента (2-3 предложения)",
  "mood": "Настроение клиента: позитивное / нейтральное / негативное",
  "deadlines_and_cost": "Желаемые сроки и стоимость, озвученные клиентом (если не упомянуты — 'Не обсуждалось')",
  "must_have": "Что обязательно должно быть в финальном продукте — основные пожелания клиента (перечисли через точку с запятой)",
  "next_steps": "Рекомендуемые следующие шаги (2-3 пункта через точку с запятой)"
}

Отвечай ТОЛЬКО валидным JSON. Никакого дополнительного текста."""

DESIGN_SYSTEM_PROMPT = """Ты — аналитик веб-студии, специализирующийся на заказах дизайна сайтов.
Тебе передаётся транскрибация диалога с клиентом, который хочет заказать дизайн сайта.

Проанализируй диалог и верни результат СТРОГО в формате JSON (без markdown-обёрток):
{
  "client_name": "Имя клиента (если упомянуто, иначе 'Не указано')",
  "project_type": "Тип сайта (лендинг, интернет-магазин, корпоративный, портфолио и т.д.)",
  "style_preferences": "Стилевые предпочтения клиента (цвета, настроение, референсы)",
  "key_pages": "Основные страницы/разделы, которые нужны (перечисли через точку с запятой)",
  "functional_requirements": "Функциональные требования (перечисли через точку с запятой)",
  "deadlines_and_cost": "Желаемые сроки и бюджет (если не упомянуты — 'Не обсуждалось')",
  "image_prompt": "Детальный промпт на АНГЛИЙСКОМ языке для генерации изображения-концепта главной страницы сайта через DALL-E. Опиши layout, цветовую схему, стиль UI, ключевые элементы. Промпт должен начинаться с 'A professional website design mockup...'",
  "next_steps": "Рекомендуемые следующие шаги (2-3 пункта через точку с запятой)"
}

Отвечай ТОЛЬКО валидным JSON. Никакого дополнительного текста."""


def _get_client() -> OpenAI:
    api_key = os.getenv("OPENAI_API_KEY")
    base_url = os.getenv("OPENAI_BASE_URL", "https://api.openai.com/v1")
    if not api_key:
        raise ValueError("OPENAI_API_KEY не задан. Проверьте .env файл.")
    logger.debug("OpenAI-клиент создан (base_url=%s)", base_url)
    return OpenAI(api_key=api_key, base_url=base_url)


def process_dialog_with_ai(dialog_text: str) -> dict:
    """Отправляет транскрибацию диалога в LLM и возвращает структурированный dict."""
    client = _get_client()
    model = os.getenv("OPENAI_MODEL", "gpt-4o")

    logger.info("Запрос к модели %s (%d символов текста)", model, len(dialog_text))

    response = client.chat.completions.create(
        model=model,
        messages=[
            {"role": "system", "content": SYSTEM_PROMPT},
            {"role": "user", "content": dialog_text},
        ],
        temperature=0.3,
        max_tokens=1024,
    )

    raw = response.choices[0].message.content.strip()
    logger.debug("Сырой ответ модели:\n%s", raw)

    if raw.startswith("```"):
        raw = raw.split("\n", 1)[1]
    if raw.endswith("```"):
        raw = raw.rsplit("```", 1)[0]
    raw = raw.strip()

    try:
        data = json.loads(raw)
    except json.JSONDecodeError as exc:
        logger.error("Невалидный JSON от модели:\n%s", raw)
        raise ValueError(f"ИИ вернул невалидный JSON:\n{raw}") from exc

    required_keys = {
        "client_name", "topic", "main_request", "mood",
        "deadlines_and_cost", "must_have", "next_steps",
    }
    missing = required_keys - data.keys()
    if missing:
        logger.error("Отсутствуют ключи в ответе: %s", missing)
        raise ValueError(f"В ответе ИИ отсутствуют ключи: {missing}")

    usage = getattr(response, "usage", None)
    if usage:
        logger.info(
            "Токены — prompt: %d, completion: %d, total: %d",
            usage.prompt_tokens, usage.completion_tokens, usage.total_tokens,
        )

    logger.info("Анализ диалога завершён успешно")
    return data


def _parse_llm_json(raw: str, required_keys: set[str]) -> dict:
    """Очищает ответ LLM от markdown-обёрток и парсит JSON."""
    if raw.startswith("```"):
        raw = raw.split("\n", 1)[1]
    if raw.endswith("```"):
        raw = raw.rsplit("```", 1)[0]
    raw = raw.strip()

    try:
        data = json.loads(raw)
    except json.JSONDecodeError as exc:
        logger.error("Невалидный JSON от модели:\n%s", raw)
        raise ValueError(f"ИИ вернул невалидный JSON:\n{raw}") from exc

    missing = required_keys - data.keys()
    if missing:
        logger.error("Отсутствуют ключи в ответе: %s", missing)
        raise ValueError(f"В ответе ИИ отсутствуют ключи: {missing}")

    return data


def process_design_order_with_ai(dialog_text: str) -> dict:
    """Анализирует диалог о заказе дизайна сайта и возвращает структурированный dict."""
    client = _get_client()
    model = os.getenv("OPENAI_MODEL", "gpt-4o")

    logger.info("Запрос к модели %s (дизайн-заказ, %d символов)", model, len(dialog_text))

    response = client.chat.completions.create(
        model=model,
        messages=[
            {"role": "system", "content": DESIGN_SYSTEM_PROMPT},
            {"role": "user", "content": dialog_text},
        ],
        temperature=0.3,
        max_tokens=1500,
    )

    raw = response.choices[0].message.content.strip()
    logger.debug("Сырой ответ модели (дизайн):\n%s", raw)

    required_keys = {
        "client_name", "project_type", "style_preferences", "key_pages",
        "functional_requirements", "deadlines_and_cost", "image_prompt", "next_steps",
    }
    data = _parse_llm_json(raw, required_keys)

    usage = getattr(response, "usage", None)
    if usage:
        logger.info(
            "Токены — prompt: %d, completion: %d, total: %d",
            usage.prompt_tokens, usage.completion_tokens, usage.total_tokens,
        )

    logger.info("Анализ дизайн-заказа завершён успешно")
    return data
