import base64
import logging
from datetime import datetime
from pathlib import Path

from jinja2 import Environment, FileSystemLoader
from weasyprint import HTML

logger = logging.getLogger("pdf_generator")

PROJECT_ROOT = Path(__file__).resolve().parent.parent
TEMPLATES_DIR = PROJECT_ROOT / "templates"
REPORTS_DIR = PROJECT_ROOT / "reports"


def _ensure_reports_dir() -> None:
    REPORTS_DIR.mkdir(parents=True, exist_ok=True)


def _render(template_name: str, data: dict) -> str:
    """Подставляет данные в указанный HTML-шаблон Jinja2."""
    env = Environment(loader=FileSystemLoader(str(TEMPLATES_DIR)))
    template = env.get_template(template_name)

    context = {
        **data,
        "generated_at": datetime.now().strftime("%d.%m.%Y %H:%M"),
    }
    html = template.render(context)
    logger.debug("HTML-шаблон '%s' отрендерен (%d символов)", template_name, len(html))
    return html


def _write_pdf(html_content: str, prefix: str) -> str:
    """Конвертирует HTML в PDF и возвращает путь к файлу."""
    _ensure_reports_dir()

    timestamp = datetime.now().strftime("%Y-%m-%d_%H-%M")
    filename = f"{prefix}_{timestamp}.pdf"
    filepath = REPORTS_DIR / filename

    logger.info("Генерация PDF: %s", filename)
    HTML(string=html_content).write_pdf(str(filepath))

    size_kb = filepath.stat().st_size / 1024
    logger.info("PDF сохранён: %s (%.1f КБ)", filepath, size_kb)
    return str(filepath)


def generate_pdf(data: dict) -> str:
    """Генерирует PDF-отчёт по клиентскому диалогу."""
    html_content = _render("report_template.html", data)
    return _write_pdf(html_content, "report")


def _image_to_data_uri(image_path: str) -> str:
    """Читает изображение и возвращает base64 data URI для встраивания в HTML."""
    path = Path(image_path)
    if not path.is_file():
        logger.warning("Файл изображения не найден: %s", image_path)
        return ""

    raw = path.read_bytes()
    b64 = base64.b64encode(raw).decode("ascii")
    logger.debug("Изображение закодировано в base64 (%d символов)", len(b64))
    return f"data:image/png;base64,{b64}"


def generate_design_pdf(data: dict) -> str:
    """Генерирует PDF-отчёт по заказу дизайна сайта (с изображением)."""
    context = {**data}
    image_path = context.get("image_path", "")
    if image_path:
        context["image_data_uri"] = _image_to_data_uri(image_path)
    else:
        context["image_data_uri"] = ""

    html_content = _render("design_report_template.html", context)
    return _write_pdf(html_content, "design_report")
