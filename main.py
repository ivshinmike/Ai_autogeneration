"""AI Client Report Generator — точка входа."""

import logging
import sys
from pathlib import Path

from utils.ai_processor import process_design_order_with_ai, process_dialog_with_ai
from utils.image_generator import generate_design_image
from utils.pdf_generator import generate_design_pdf, generate_pdf

LOG_DIR = Path(__file__).resolve().parent / "logs"
LOG_DIR.mkdir(exist_ok=True)

logging.basicConfig(
    level=logging.DEBUG,
    format="%(asctime)s [%(levelname)s] %(name)s — %(message)s",
    datefmt="%Y-%m-%d %H:%M:%S",
    handlers=[
        logging.FileHandler(LOG_DIR / "app.log", encoding="utf-8"),
        logging.StreamHandler(sys.stdout),
    ],
)
logger = logging.getLogger("main")

SAMPLE_CLIENT_DIALOG = """
Оператор: Добрый день! Компания «ТехноСервис», меня зовут Анна. Чем могу помочь?
Клиент: Здравствуйте, меня зовут Дмитрий Волков. У меня проблема с заказом №45892.
Оператор: Дмитрий, давайте разберёмся. Что именно случилось?
Клиент: Я заказал ноутбук две недели назад, оплатил, но до сих пор не получил ни посылку, ни трек-номер.
Оператор: Понимаю ваше беспокойство. Сейчас проверю статус вашего заказа... 
Дмитрий, вижу, что произошла задержка на складе. Заказ будет отправлен сегодня, 
и я лично прослежу, чтобы вам пришёл трек-номер на почту в течение часа.
Клиент: Хорошо, спасибо. Надеюсь, на этот раз всё будет вовремя.
Оператор: Обязательно! Приносим извинения за неудобства. Хорошего дня!
""".strip()

SAMPLE_DESIGN_DIALOG = """
Менеджер: Добрый день! Студия «PixelCraft», меня зовут Алексей. Вы оставляли заявку на разработку сайта?
Клиент: Да, здравствуйте! Меня зовут Елена Смирнова, я владелица кофейни «Brew & Co.».
Менеджер: Елена, расскажите, какой сайт вам нужен?
Клиент: Нам нужен лендинг для кофейни. Хотим, чтобы люди могли посмотреть меню, 
узнать адрес и забронировать столик онлайн.
Менеджер: Отлично! Есть ли предпочтения по стилю?
Клиент: Да, хочется что-то тёплое, уютное. Основные цвета — коричневый, кремовый, 
может быть тёмно-зелёный как акцент. Смотрели сайты вроде «Blue Bottle Coffee» — 
нравится их минимализм, но хочется чуть больше уюта и фотографий.
Менеджер: Понял. Какие разделы должны быть на сайте?
Клиент: Главная с красивым фото, меню с ценами, раздел «О нас» с историей кофейни, 
контакты с картой и форма бронирования столика.
Менеджер: А по функционалу — нужна ли, например, онлайн-оплата или интеграция с соцсетями?
Клиент: Оплата не нужна, но хотим виджет Инстаграма с нашими фото и кнопки соцсетей. 
И ещё чтобы сайт хорошо выглядел на телефоне.
Менеджер: Конечно, адаптивность обязательна. Какие сроки и бюджет вы рассматриваете?
Клиент: Бюджет — до 80 тысяч рублей. Хотели бы получить готовый сайт через 3 недели.
Менеджер: Хорошо, Елена, это реалистичные рамки. Подготовим коммерческое предложение сегодня!
""".strip()

SAMPLE_DESIGN_DIALOG_2 = """
Менеджер: Здравствуйте! Веб-студия «Forma», меня зовут Игорь. Слушаю вас.
Клиент: Привет, я Артём Касаткин, совладелец фитнес-клуба «IronPulse». 
Нам нужен современный сайт, потому что старый выглядит как из 2010-го.
Менеджер: Артём, понял. Какой формат видите — многостраничный или лендинг?
Клиент: Многостраничный. У нас три зала, бассейн, сауна, групповые программы — 
всё это нужно показать отдельно. Плюс расписание тренировок и цены на абонементы.
Менеджер: Какие ещё разделы нужны?
Клиент: Главная страница с видео-баннером — у нас есть крутой ролик с дрона по залу. 
Страница «Тренеры» с фото и описанием каждого. Раздел акций и блог с советами по тренировкам. 
Ну и, конечно, контакты с картой.
Менеджер: По стилю — какое настроение должен передавать сайт?
Клиент: Энергичный, мощный, но без агрессии. Тёмный фон — чёрный или очень тёмно-серый, 
яркие акценты — оранжевый или неоново-зелёный. Шрифты крупные, жирные. 
Смотрели сайт Nike Training — вот такой уровень визуала хотим.
Менеджер: А по функциональности? Нужна ли онлайн-запись или покупка абонемента?
Клиент: Да, обязательно! Онлайн-запись на пробное занятие и покупка абонемента 
с онлайн-оплатой через карту. Ещё хотим личный кабинет, чтобы клиент мог видеть 
свой абонемент, расписание и историю посещений.
Менеджер: Серьёзный проект. Какие сроки и бюджет?
Клиент: Бюджет — 250–300 тысяч рублей. Сроки — полтора месяца максимум, 
потому что 1 сентября у нас большой запуск новой программы и нужно всё запустить до этого.
Менеджер: Артём, отличный бриф. Подготовим детальное КП и концепт до конца недели!
""".strip()

DESIGN_DIALOGS = [SAMPLE_DESIGN_DIALOG, SAMPLE_DESIGN_DIALOG_2]


def read_dialog(source: str | None, report_type: str) -> str:
    """Читает диалог из файла или возвращает встроенный пример."""
    if source is None:
        logger.info("Файл не указан — используется встроенный пример диалога.")
        if report_type == "design":
            return _choose_design_sample()
        return SAMPLE_CLIENT_DIALOG

    path = Path(source)
    if not path.is_file():
        logger.error("Файл не найден: %s", source)
        sys.exit(1)

    text = path.read_text(encoding="utf-8").strip()
    if not text:
        logger.error("Файл пуст: %s", source)
        sys.exit(1)

    logger.info("Загружен диалог из файла: %s (%d символов)", source, len(text))
    return text


def _choose_design_sample() -> str:
    """Выбор встроенного примера дизайн-диалога."""
    print()
    print("Доступные примеры диалогов:")
    print("  1 — Кофейня «Brew & Co.» (лендинг, уютный стиль)")
    print("  2 — Фитнес-клуб «IronPulse» (многостраничный, энергичный стиль)")
    print()
    while True:
        choice = input("Какой пример использовать? (1/2): ").strip()
        if choice in ("1", "2"):
            idx = int(choice) - 1
            logger.info("Выбран пример диалога #%s", choice)
            return DESIGN_DIALOGS[idx]
        print("Введите 1 или 2.")


def choose_report_type() -> str:
    """Интерактивный выбор типа отчёта."""
    print()
    print("Выберите тип отчёта:")
    print("  1 — Клиентский отчёт (анализ обращения)")
    print("  2 — Дизайн-отчёт (заказ дизайна сайта + генерация концепта)")
    print()

    while True:
        choice = input("Ваш выбор (1/2): ").strip()
        if choice == "1":
            return "client"
        if choice == "2":
            return "design"
        print("Введите 1 или 2.")


def run_client_report(dialog_text: str) -> None:
    """Пайплайн: клиентский отчёт."""
    logger.info("[1/3] Отправка диалога в ИИ для анализа...")
    try:
        report_data = process_dialog_with_ai(dialog_text)
    except Exception:
        logger.exception("Ошибка при обработке ИИ")
        sys.exit(1)

    logger.info("[2/3] Анализ завершён. Результат:")
    for key, value in report_data.items():
        logger.info("  %s: %s", key, value)

    logger.info("[3/3] Генерация PDF-отчёта...")
    try:
        pdf_path = generate_pdf(report_data)
    except Exception:
        logger.exception("Ошибка при генерации PDF")
        sys.exit(1)

    logger.info("Отчёт успешно создан: %s", pdf_path)


def run_design_report(dialog_text: str) -> None:
    """Пайплайн: дизайн-отчёт с генерацией изображения."""
    logger.info("[1/4] Отправка диалога в ИИ для анализа дизайн-заказа...")
    try:
        report_data = process_design_order_with_ai(dialog_text)
    except Exception:
        logger.exception("Ошибка при обработке ИИ")
        sys.exit(1)

    logger.info("[2/4] Анализ завершён. Результат:")
    for key, value in report_data.items():
        logger.info("  %s: %s", key, value)

    logger.info("[3/4] Генерация концепт-изображения через DALL-E...")
    try:
        image_path = generate_design_image(report_data["image_prompt"])
        report_data["image_path"] = image_path
        logger.info("Изображение готово: %s", image_path)
    except Exception:
        logger.exception("Ошибка при генерации изображения — отчёт будет без картинки")
        report_data["image_path"] = ""

    logger.info("[4/4] Генерация PDF-отчёта...")
    try:
        pdf_path = generate_design_pdf(report_data)
    except Exception:
        logger.exception("Ошибка при генерации PDF")
        sys.exit(1)

    logger.info("Дизайн-отчёт успешно создан: %s", pdf_path)


def main() -> None:
    logger.info("=" * 50)
    logger.info("  AI Client Report Generator — запуск")
    logger.info("=" * 50)

    report_type = choose_report_type()
    logger.info("Выбран тип отчёта: %s", report_type)

    source = sys.argv[1] if len(sys.argv) > 1 else None
    dialog_text = read_dialog(source, report_type)

    if report_type == "client":
        run_client_report(dialog_text)
    else:
        run_design_report(dialog_text)


if __name__ == "__main__":
    main()
