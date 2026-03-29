import base64
import logging
import os
from datetime import datetime
from pathlib import Path

from dotenv import load_dotenv
from openai import OpenAI

load_dotenv()

logger = logging.getLogger("image_generator")

PROJECT_ROOT = Path(__file__).resolve().parent.parent
IMAGES_DIR = PROJECT_ROOT / "reports" / "images"


def _get_client() -> OpenAI:
    api_key = os.getenv("OPENAI_API_KEY")
    base_url = os.getenv("OPENAI_BASE_URL", "https://api.openai.com/v1")
    if not api_key:
        raise ValueError("OPENAI_API_KEY не задан. Проверьте .env файл.")
    return OpenAI(api_key=api_key, base_url=base_url)


def generate_design_image(prompt: str) -> str:
    """Генерирует изображение через DALL-E и возвращает абсолютный путь к файлу."""
    IMAGES_DIR.mkdir(parents=True, exist_ok=True)

    client = _get_client()
    model = os.getenv("OPENAI_IMAGE_MODEL", "dall-e-3")

    logger.info("Генерация изображения моделью %s", model)
    logger.debug("Промпт для генерации:\n%s", prompt)

    response = client.images.generate(
        model=model,
        prompt=prompt,
        n=1,
        size="1024x1024",
        response_format="b64_json",
    )

    image_b64 = response.data[0].b64_json
    revised_prompt = getattr(response.data[0], "revised_prompt", None)
    if revised_prompt:
        logger.info("DALL-E уточнил промпт: %s", revised_prompt)

    timestamp = datetime.now().strftime("%Y-%m-%d_%H-%M-%S")
    filename = f"design_{timestamp}.png"
    filepath = IMAGES_DIR / filename

    filepath.write_bytes(base64.b64decode(image_b64))

    size_kb = filepath.stat().st_size / 1024
    logger.info("Изображение сохранено: %s (%.1f КБ)", filepath, size_kb)

    return str(filepath)
