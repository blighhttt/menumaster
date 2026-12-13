from pathlib import Path
from docx import Document
from docx.enum.section import WD_SECTION
from docx.enum.style import WD_STYLE_TYPE
from docx.enum.table import WD_CELL_VERTICAL_ALIGNMENT, WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_BREAK, WD_LINE_SPACING
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Cm, Mm, Pt, RGBColor

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "report" / "MenuMaster_report.docx"
SHOTS = ROOT / "report" / "screenshots"

doc = Document()
sec = doc.sections[0]
sec.page_width, sec.page_height = Mm(210), Mm(297)
sec.left_margin, sec.right_margin = Mm(30), Mm(10)
sec.top_margin, sec.bottom_margin = Mm(20), Mm(25)
sec.header_distance, sec.footer_distance = Mm(10), Mm(12)

styles = doc.styles
normal = styles["Normal"]
normal.font.name = "Times New Roman"
normal.font.size = Pt(14)
normal._element.rPr.rFonts.set(qn("w:eastAsia"), "Times New Roman")
normal.paragraph_format.line_spacing_rule = WD_LINE_SPACING.SINGLE
normal.paragraph_format.space_after = Pt(0)
normal.paragraph_format.first_line_indent = Cm(1.25)
normal.paragraph_format.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY

for name, size, bold in [("Title", 12, True), ("Heading 1", 14, True), ("Heading 2", 14, True), ("Heading 3", 14, False)]:
    st = styles[name]
    st.font.name = "Times New Roman"
    st.font.size = Pt(size)
    st.font.bold = bold
    st._element.rPr.rFonts.set(qn("w:eastAsia"), "Times New Roman")
    st.paragraph_format.space_before = Pt(0)
    st.paragraph_format.space_after = Pt(10 if name == "Heading 1" else 6)
    st.paragraph_format.line_spacing_rule = WD_LINE_SPACING.SINGLE
    st.paragraph_format.first_line_indent = Cm(1.25) if name != "Title" else Cm(0)

if "Caption MM" not in styles:
    cap = styles.add_style("Caption MM", WD_STYLE_TYPE.PARAGRAPH)
else:
    cap = styles["Caption MM"]
cap.font.name = "Times New Roman"
cap.font.size = Pt(14)
cap._element.rPr.rFonts.set(qn("w:eastAsia"), "Times New Roman")
cap.paragraph_format.alignment = WD_ALIGN_PARAGRAPH.CENTER
cap.paragraph_format.first_line_indent = Cm(0)
cap.paragraph_format.space_before = Pt(5)
cap.paragraph_format.space_after = Pt(6)

def set_cell_text(cell, text, bold=False, size=12):
    cell.text = ""
    p = cell.paragraphs[0]
    p.paragraph_format.first_line_indent = Cm(0)
    p.paragraph_format.space_after = Pt(0)
    r = p.add_run(text)
    r.bold = bold
    r.font.name = "Times New Roman"
    r.font.size = Pt(size)
    r._element.rPr.rFonts.set(qn("w:eastAsia"), "Times New Roman")
    cell.vertical_alignment = WD_CELL_VERTICAL_ALIGNMENT.CENTER

def shade(cell, fill):
    tcPr = cell._tc.get_or_add_tcPr()
    shd = OxmlElement("w:shd")
    shd.set(qn("w:fill"), fill)
    tcPr.append(shd)

def p(text="", *, bold=False, align=None, indent=True, size=None, space_after=0, italic=False):
    para = doc.add_paragraph()
    para.paragraph_format.first_line_indent = Cm(1.25) if indent else Cm(0)
    para.paragraph_format.space_after = Pt(space_after)
    para.paragraph_format.line_spacing_rule = WD_LINE_SPACING.SINGLE
    para.alignment = align if align is not None else WD_ALIGN_PARAGRAPH.JUSTIFY
    run = para.add_run(text)
    run.bold, run.italic = bold, italic
    run.font.name = "Times New Roman"
    run.font.size = Pt(size or 14)
    run._element.rPr.rFonts.set(qn("w:eastAsia"), "Times New Roman")
    return para

def heading(text, level=1):
    para = doc.add_paragraph(text, style=f"Heading {level}")
    para.alignment = WD_ALIGN_PARAGRAPH.LEFT
    return para

def page_break():
    doc.add_page_break()

def add_image(filename, caption, width_cm=15.8):
    para = doc.add_paragraph()
    para.paragraph_format.first_line_indent = Cm(0)
    para.paragraph_format.space_after = Pt(0)
    para.alignment = WD_ALIGN_PARAGRAPH.CENTER
    para.add_run().add_picture(str(SHOTS / filename), width=Cm(width_cm))
    c = doc.add_paragraph(caption, style="Caption MM")
    c.keep_with_next = False

def add_page_field(paragraph):
    paragraph.alignment = WD_ALIGN_PARAGRAPH.CENTER
    paragraph.paragraph_format.first_line_indent = Cm(0)
    run = paragraph.add_run()
    begin = OxmlElement("w:fldChar"); begin.set(qn("w:fldCharType"), "begin")
    instr = OxmlElement("w:instrText"); instr.set(qn("xml:space"), "preserve"); instr.text = " PAGE "
    separate = OxmlElement("w:fldChar"); separate.set(qn("w:fldCharType"), "separate")
    text = OxmlElement("w:t"); text.text = "3"
    end = OxmlElement("w:fldChar"); end.set(qn("w:fldCharType"), "end")
    for el in (begin, instr, separate, text, end): run._r.append(el)

def add_table(headers, rows, widths=None, font_size=12):
    table = doc.add_table(rows=1, cols=len(headers))
    table.alignment = WD_TABLE_ALIGNMENT.CENTER
    table.style = "Table Grid"
    for i, h in enumerate(headers):
        set_cell_text(table.rows[0].cells[i], h, bold=True, size=font_size)
        shade(table.rows[0].cells[i], "E8E4D8")
    for row in rows:
        cells = table.add_row().cells
        for i, value in enumerate(row):
            set_cell_text(cells[i], str(value), size=font_size)
    if widths:
        for row in table.rows:
            for i, w in enumerate(widths):
                row.cells[i].width = Cm(w)
    return table

# 1. Титульный лист
for _ in range(2): p("", size=12, indent=False)
p("МИНИСТЕРСТВО НАУКИ И ВЫСШЕГО ОБРАЗОВАНИЯ РЕСПУБЛИКИ КАЗАХСТАН", bold=True, align=WD_ALIGN_PARAGRAPH.CENTER, indent=False, size=12)
p("НАО «КАЗАХСКИЙ НАЦИОНАЛЬНЫЙ ИССЛЕДОВАТЕЛЬСКИЙ ТЕХНИЧЕСКИЙ УНИВЕРСИТЕТ ИМЕНИ К. И. САТПАЕВА»", bold=True, align=WD_ALIGN_PARAGRAPH.CENTER, indent=False, size=12)
p("Институт: ______________________________________________", align=WD_ALIGN_PARAGRAPH.CENTER, indent=False, size=12, space_after=4)
p("Кафедра: _______________________________________________", align=WD_ALIGN_PARAGRAPH.CENTER, indent=False, size=12)
for _ in range(3): p("", size=12, indent=False)
p("ОТЧЁТ О РАЗРАБОТКЕ ВЕБ-ПРИЛОЖЕНИЯ MENUMASTER", bold=True, align=WD_ALIGN_PARAGRAPH.CENTER, indent=False, size=12)
p("Образовательная программа: ______________________________", align=WD_ALIGN_PARAGRAPH.CENTER, indent=False, size=12)
for _ in range(4): p("", size=12, indent=False)
tbl = doc.add_table(rows=4, cols=2)
tbl.alignment = WD_TABLE_ALIGNMENT.CENTER
tbl.autofit = False
for row, left, right in [
    (0, "Выполнила:", "ФИО: __________________________"),
    (1, "", "Группа: ________________________"),
    (2, "Преподаватель:", "ФИО: __________________________"),
    (3, "", "Должность: _____________________"),
]:
    set_cell_text(tbl.rows[row].cells[0], left, size=12)
    set_cell_text(tbl.rows[row].cells[1], right, size=12)
    for cell in tbl.rows[row].cells:
        cell._tc.get_or_add_tcPr().append(OxmlElement("w:tcBorders"))
for _ in range(4): p("", size=12, indent=False)
p("Алматы 2026", align=WD_ALIGN_PARAGRAPH.CENTER, indent=False, size=12)

# 2. Содержание
page_break()
p("СОДЕРЖАНИЕ", bold=True, align=WD_ALIGN_PARAGRAPH.CENTER, indent=False)
toc = [
    ("Введение", 3),
    ("1 Замысел и авторский вклад", 4),
    ("1.1 Идея, актуальность и пользовательский сценарий", 4),
    ("1.2 Вклад автора и роль искусственного интеллекта", 4),
    ("2 Устройство веб-приложения", 6),
    ("2.1 Архитектура и технологии", 6),
    ("2.2 Генерация блюд и проверка данных", 7),
    ("3 Путь пользователя и расчёт экономики блюда", 8),
    ("3.1 Выбор концепции и настроения", 8),
    ("3.2 Получение вариантов блюд", 10),
    ("3.3 Расчёт себестоимости, цены и маржи", 11),
    ("3.4 Корзина, дизайн и экспорт", 12),
    ("4 Проверка и фактическое состояние функций", 16),
    ("Заключение", 18),
    ("Перечень использованных терминов и сокращений", 19),
    ("Список использованных источников", 20),
    ("Приложение А. Структура и ключевые файлы проекта", 21),
    ("Приложение Б. Протокол проверки", 22),
]
for title, num in toc:
    para = doc.add_paragraph()
    para.paragraph_format.first_line_indent = Cm(0)
    para.paragraph_format.space_after = Pt(0)
    para.paragraph_format.tab_stops.add_tab_stop(Cm(16), alignment=2)
    para.add_run(title)
    para.add_run("\t" + str(num))

# New section: visible numbering begins at introduction, physical page 3
intro_sec = doc.add_section(WD_SECTION.NEW_PAGE)
intro_sec.page_width, intro_sec.page_height = Mm(210), Mm(297)
intro_sec.left_margin, intro_sec.right_margin = Mm(30), Mm(10)
intro_sec.top_margin, intro_sec.bottom_margin = Mm(20), Mm(25)
intro_sec.header_distance, intro_sec.footer_distance = Mm(10), Mm(12)
intro_sec.footer.is_linked_to_previous = False
add_page_field(intro_sec.footer.paragraphs[0])
pg = OxmlElement("w:pgNumType"); pg.set(qn("w:start"), "3")
intro_sec._sectPr.append(pg)

# 3. Введение
heading("Введение", 1)
p("Идея MenuMaster появилась из личного наблюдения автора. Жизнь в Алматы и интерес к городским кафе позволили заметить, что меню передаёт характер заведения не только перечнем блюд, но и языком описаний, композицией, ценами и визуальным оформлением. Возник вопрос: можно ли ещё на этапе замысла кафе собрать цельное меню и одновременно увидеть ориентировочную себестоимость блюд, цену продажи и маржу.")
p("Актуальность темы связана с заметным масштабом сферы общественного питания Алматы. В официальном статистическом сборнике за 2025 год объём услуг по предоставлению питания и напитков в городе указан на уровне 625 527,5 млн тенге [2]. Для учебного проекта это подтверждает практический контекст: владельцу будущего заведения важно согласовать концепцию, ассортимент и экономику блюда до запуска.")
p("Цель работы — разработать и проверить прототип веб-приложения MenuMaster, которое проводит пользователя от идеи заведения до готового макета меню с ориентировочными экономическими показателями.")
p("Для достижения цели поставлены задачи: сформировать пошаговый пользовательский сценарий; реализовать генерацию вариантов блюд; рассчитать себестоимость, цену, маржу и прибыль; обеспечить отбор блюд в корзину; предложить варианты дизайна; подготовить экран готового меню и экспорт; проверить сценарий в настольном и мобильном режимах.")
p("Объектом исследования является процесс предварительного проектирования меню кафе. Предметом — программные и интерфейсные решения, связывающие концепцию заведения, генерацию блюд и расчёт их экономики. Практическая значимость состоит в возможности быстро получить демонстрационный набор блюд и обсудить его до составления профессиональных технологических карт.")

# 4. Раздел 1
page_break(); heading("1 Замысел и авторский вклад", 1)
heading("1.1 Идея, актуальность и пользовательский сценарий", 2)
p("MenuMaster задуман как визуальный мастер, а не как обычная форма. Пользователь выбирает формат заведения, настроение, категорию блюда, ограничения, целевую маржу и бюджет. Затем он получает варианты, изучает состав затрат, добавляет подходящие позиции в меню, выбирает дизайн и переходит к скачиванию.")
p("Интерфейс использует кремовый фон, оттенки матча и красный акцент. Визуальная история «Цезарь» сопровождает прохождение формы: пустая тарелка постепенно получает курицу, ромэн, сухарики, пармезан и соус. При этом ингредиенты служат только анимацией, а данные блюд формируются генератором.")
heading("1.2 Вклад автора и роль искусственного интеллекта", 2)
p("Автор проекта придумала идею MenuMaster, определила последовательность шагов пользователя, сформулировала требования к расчётам и внешнему виду, предложила анимацию с тарелкой и финальный декоративный чек, а также составляла промпты. Искусственный интеллект применялся как инструмент реализации отдельных частей и как опциональный источник вариантов блюд.")
p("Принципиальное решение проекта — не доверять экономические показатели только тексту модели. После получения данных сервер проверяет обязательные поля, суммирует стоимость ингредиентов и заново вычисляет маржу. При отсутствии API-ключа приложение использует локальный генератор, поэтому базовый сценарий остаётся доступным.")

# 5. Рисунок 1
page_break(); p("Главная страница знакомит пользователя с назначением сервиса и предлагает начать проект. Её фактический вид показан на рисунке 1.")
add_image("01_home.png", "Рисунок 1 − Главная страница MenuMaster", 15.8)
p("Кадр получен 13 декабря 2026 года при локальном запуске проекта. Справа видна начальная пустая тарелка визуальной истории.", italic=True, size=12, indent=False)

# 6. Раздел 2
page_break(); heading("2 Устройство веб-приложения", 1)
heading("2.1 Архитектура и технологии", 2)
p("MenuMaster реализован как Django-приложение на Python. Django предоставляет маршрутизацию, шаблоны, обработку HTTP-запросов, авторизацию и работу с базой данных [3]. В текущей конфигурации используется SQLite. Интерфейс построен на HTML, CSS и JavaScript; статические файлы обслуживаются через WhiteNoise.")
add_table(["Уровень", "Компоненты", "Назначение"], [
    ("Клиент", "home.html, app.js, site.css", "Форма, анимация, корзина, макет меню, экспорт"),
    ("Сервер", "views.py, urls.py", "Страница и API генерации/сохранения"),
    ("Логика", "generator.py", "Промпт, локальные варианты, валидация, расчёты"),
    ("Данные", "models.py, SQLite", "Сохранённые меню авторизованных пользователей"),
], [2.6, 5.4, 8.0], 11)
p("Браузер отправляет параметры формы POST-запросом на адрес /api/generate/. Сервер возвращает JSON с карточками блюд и аналитикой. Корзина гостя хранится в localStorage. Для авторизованного пользователя предусмотрено серверное сохранение выбранных позиций.")
p("В проекте подключены внешние клиентские библиотеки: Tailwind CSS для части оформления, html2canvas для PNG-экспорта и QRCode.js для QR-кода. PDF формируется через стандартную печать браузера, то есть отдельного серверного PDF-генератора нет.")

# 7. AI workflow
page_break(); heading("2.2 Генерация блюд и проверка данных", 2)
p("Рабочий поток начинается в JavaScript: поля формы преобразуются в JSON. Представление generate в views.py проверяет категорию и запрос. Если в переменной окружения LLM_API_KEY или GEMINI_API_KEY есть ключ, вызывается generate_with_gemini. Промпт требует строгий JSON, учитывает формат заведения, настроение, сезон, бюджет, фильтры и доступность продуктов в Алматы. Структурированный ответ удобен для программной обработки [4].")
p("После ответа функция _validate проверяет обязательные поля, диапазон маржи и список ингредиентов. Серверная функция _analytics не принимает итоговые числа модели на веру: она суммирует ingredient.cost, сопоставляет цену и рассчитывает фактическую маржу. При ошибке или отсутствии ключа вызывается generate_items — локальный детерминированный генератор.")
add_table(["Шаг", "Результат"], [
    ("1. Ввод", "Концепция, настроение, категория, запрос, ограничения, маржа, бюджет"),
    ("2. Генерация", "Gemini при наличии ключа либо локальный резервный набор"),
    ("3. Валидация", "Проверка структуры, цены, ингредиентов и диапазонов"),
    ("4. Пересчёт", "Себестоимость, фактическая маржа и прибыль"),
    ("5. Вывод", "Карточки блюд, корзина, макет и экспорт"),
], [4.0, 12.0], 12)
p("Во время контрольного запуска ключи намеренно не задавались. Это позволило воспроизводимо проверить резервную ветвь без внешнего сетевого ответа. Следовательно, отчёт подтверждает работоспособность локальной генерации; качество ответа Gemini в данном прогоне не оценивалось.")

# 8. Концепция
page_break(); heading("3 Путь пользователя и расчёт экономики блюда", 1)
heading("3.1 Выбор концепции и настроения", 2)
p("Проверочный сценарий начался с перехода к форме. После выбора формата современного кафе и матча-бара в тарелке появилась курица. Это состояние показано на рисунке 2. Анимация привязана к реальному событию change и не изменяет данные генератора.")
add_image("02_concept_chicken.png", "Рисунок 2 − Выбор формата заведения и первое состояние тарелки", 15.4)

# 9. Настроение
page_break(); p("После выбора настроения «Лёгкий ЗОЖ и баланс» к композиции добавился ромэн (рисунок 3). Состояния не дублируются: интерфейс меняет классы этапа, а не создаёт повторные ингредиенты.")
add_image("03_concept_romaine.png", "Рисунок 3 − Выбор настроения и второе состояние тарелки", 15.8)
p("На мобильном экране тарелка становится компактнее и остаётся в нижней части окна, что дополнительно проверено в разделе 4.")

# 10. Результаты
page_break(); heading("3.2 Получение вариантов блюд", 2)
p("Для примера выбраны категория «Боулы», веганский фильтр, целевая маржа 70 %, бюджет 3 000 ₸ и текстовый запрос на боул с киноа. После отправки формы сервер вернул карточки вариантов. Результат генерации показан на рисунке 4.")
add_image("04_generation_results.png", "Рисунок 4 − Результаты генерации блюд", 15.8)
p("Локальный резервный набор формирует демонстрационные позиции и добавляет к описанию выбранные ограничения. Это прототип концепции, а не утверждённая технологическая карта.", italic=True, size=12, indent=False)

# 11. Экономика
page_break(); heading("3.3 Расчёт себестоимости, цены и маржи", 2)
p("Реальный результат запуска для блюда «Матча-боул „Медеу“» содержит три строки затрат: растительная основа — 420 ₸, овощи и зелень — 220 ₸, соус и специи — 150 ₸. Себестоимость C вычисляется суммой:")
p("C = Σ cᵢ = 420 + 220 + 150 = 790 ₸.                                      (1)", align=WD_ALIGN_PARAGRAPH.CENTER, indent=False)
p("При целевой марже m = 70 % предварительная цена равна:")
p("P₀ = C / (1 − m / 100) = 790 / 0,30 = 2 633,33 ₸.                       (2)", align=WD_ALIGN_PARAGRAPH.CENTER, indent=False)
p("Код округляет цену до ближайших 100 ₸, поэтому P = 2 600 ₸. После округления фактическая маржа пересчитывается:")
p("M = (P − C) / P × 100 = 69,6 %; прибыль = P − C = 1 810 ₸.             (3)", align=WD_ALIGN_PARAGRAPH.CENTER, indent=False)
p("Числа интерфейса и строки ингредиентов показаны на рисунке 5.")
add_image("05_dish_economics.png", "Рисунок 5 − Расчёт экономики конкретного блюда", 13.2)

# 12. Корзина
page_break(); heading("3.4 Корзина, дизайн и экспорт", 2)
p("Кнопка «В меню» переносит выбранное блюдо в корзину. На рисунке 6 показан список выбранных позиций после добавления проверочного блюда. Для гостя список сохраняется в локальном хранилище браузера.")
add_image("06_cart.png", "Рисунок 6 − Корзина с выбранным блюдом", 14.2)

# 13. Дизайн
page_break(); p("Следующий шаг предлагает визуальные шаблоны меню. В проверке выбран вариант Esentai; экран выбора приведён на рисунке 7.")
add_image("07_design.png", "Рисунок 7 − Выбор дизайна меню", 15.8)
p("Шаблон меняет оформление уже выбранных данных и не пересчитывает цену или себестоимость.")

# 14. Готовое меню
page_break(); p("После перехода к экспорту существующий макет меню поднимается и получает финальное состояние анимации тарелки. Готовый макет показан на рисунке 8.")
add_image("08_ready_menu_receipt.png", "Рисунок 8 − Готовое меню перед экспортом", 15.8)
p("Декоративный чек с текстом «Сессия № 40» реализован в app.js и site.css, однако в контрольном кадре он визуально не появился. Поэтому функция отмечена как требующая доработки; данные экономики меню от неё не зависят.", italic=True, size=12, indent=False)

# 15. Экспорт
page_break(); p("На финальном экране доступны кнопки скачивания PNG, печати или сохранения PDF через браузер и создания QR-кода (рисунок 9). В ходе проверки PNG-файл menu-a4.png был действительно скачан и открыт как изображение размером 1520 × 1800 пикселей.")
add_image("09_export_controls.png", "Рисунок 9 − Кнопки скачивания готового меню", 15.8)
p("Печать/PDF не запускалась автоматически, чтобы не подтверждать результат системного диалога без визуальной проверки. Кнопка присутствует и вызывает window.print().", italic=True, size=12, indent=False)

# 16. Проверка
page_break(); heading("4 Проверка и фактическое состояние функций", 1)
p("Проект запущен локально командой python manage.py runserver. Сценарий выполнен в Google Chrome через Playwright. Проверены загрузка страницы, изменение формы, два состояния тарелки, генерация без API-ключа, раскрытие расчёта, корзина, выбор дизайна, переход к экспорту и скачивание PNG.")
add_table(["Проверка", "Результат"], [
    ("python manage.py check", "Ошибок конфигурации не выявлено"),
    ("Настольный сценарий", "Пройден от главной страницы до PNG"),
    ("Возврат между шагами", "Состояние выбранных блюд и классы ингредиентов сохраняются без дублирования"),
    ("Мобильный экран 390 × 844", "Форма и компактная тарелка отображаются"),
    ("PNG-экспорт", "Скачан menu-a4.png, 1520 × 1800"),
], [6.5, 9.5], 11)
p("Мобильный кадр приведён на рисунке 10. Он подтверждает уменьшение тарелки; окончательная ручная проверка на физическом телефоне остаётся желательной.")
add_image("10_mobile_concept.png", "Рисунок 10 − Форма и тарелка на мобильном экране", 6.0)

# 17. Фактическое состояние
page_break(); heading("4.1 Реализованные функции и ограничения", 2)
add_table(["Функция", "Фактическое состояние"], [
    ("Пошаговая форма", "Работает; поля передаются в API генерации"),
    ("Локальная генерация", "Работает без внешнего ключа"),
    ("Gemini", "Код вызова и промпт есть; в контрольном запуске не проверялся"),
    ("Экономика", "Себестоимость, цена, маржа и прибыль пересчитываются сервером"),
    ("Корзина", "Работает в localStorage; серверное сохранение предусмотрено для входа"),
    ("Шаблоны", "Работают как визуальные варианты"),
    ("PNG", "Работает и проверен скачиванием"),
    ("PDF", "Реализован через печать браузера; файл не проверен в этом прогоне"),
    ("QR-код", "Кнопка и клиентская библиотека есть; полезная ссылка зависит от введённого адреса"),
    ("Анимация тарелки", "Работает на проверенных этапах; reduced motion задан стилями"),
    ("Финальный чек", "Разметка создаётся скриптом, но в реальном финальном кадре не видна"),
], [5.5, 10.5], 10)
p("Ограничение расчётов состоит в том, что локальная ветвь использует укрупнённые демонстрационные строки ингредиентов. Она не заменяет технологические карты, закупочные накладные, нормы потерь и профессиональный расчёт производства. Фильтры влияют на подписи и набор базовых строк, но не гарантируют полноценную диетологическую экспертизу.")
p("Таким образом, проект является работающим учебным прототипом планирования меню. Для практического внедрения необходимы каталог сырья с актуальными закупочными ценами, версии рецептур, единицы измерения, нормы отходов, аудит аллергенов и автоматические интеграционные тесты внешнего ИИ.")

# 18. Заключение
page_break(); heading("Заключение", 1)
p("Цель проекта достигнута на уровне учебного прототипа: создано веб-приложение, которое связывает идею заведения, варианты блюд, экономические показатели, выбор оформления и экспорт макета. Реальный локальный запуск подтвердил основной пользовательский путь от главной страницы до скачанного PNG.")
p("На примере «Матча-боула „Медеу“» показано, что сервер суммирует затраты 420, 220 и 150 ₸, получает себестоимость 790 ₸, рассчитывает цену 2 600 ₸ после округления, фактическую маржу 69,6 % и прибыль 1 810 ₸. Это делает логику расчёта прозрачной для пользователя.")
p("Авторский вклад выражен в постановке задачи, концепции MenuMaster, структуре сценария, требованиях к интерфейсу и расчётам, идее анимации тарелки и финального чека, а также в подготовке промптов. ИИ выступал вспомогательным инструментом реализации, тогда как ключевые решения и критерии результата задавались автором.")
p("Наиболее важные направления развития — переход от демонстрационных ингредиентов к технологическим картам, проверка Gemini с рабочим ключом, отдельная генерация PDF, ручное тестирование доступности и исправление видимости декоративного чека. После этих шагов прототип сможет точнее поддерживать раннее планирование меню кафе.")

# 19. Термины
page_break(); heading("Перечень использованных терминов и сокращений", 1)
add_table(["Термин", "Определение"], [
    ("API", "Программный интерфейс обмена данными между браузером, сервером и внешним сервисом"),
    ("Django", "Веб-фреймворк на Python, использованный в серверной части"),
    ("JSON", "Текстовый формат структурированных данных"),
    ("LLM", "Большая языковая модель; в проекте предусмотрен вызов Gemini"),
    ("localStorage", "Локальное хранилище браузера, используемое для корзины гостя"),
    ("Себестоимость", "Сумма указанных затрат на ингредиенты блюда"),
    ("Маржа", "Доля разницы между ценой и себестоимостью в цене продажи"),
    ("Промпт", "Инструкция, передаваемая языковой модели"),
    ("Резервная генерация", "Локальное формирование вариантов без внешнего API"),
    ("UI", "Пользовательский интерфейс"),
], [4.2, 11.8], 11)

# 20. Источники
page_break(); heading("Список использованных источников", 1)
sources = [
    "1. СТ КазНИТУ–09–2023. Работы учебные. Общие требования к построению, изложению, оформлению и содержанию текстового и графического материала. — Алматы: Satbayev University, 2023. — 49 с.",
    "2. Бюро национальной статистики Республики Казахстан. Регионы Казахстана в 2025 году: статистический сборник. Раздел 2.17 «Предоставление услуг по обеспечению питанием и напитками» [Электронный ресурс]. — URL: https://stat.gov.kz/upload/iblock/b7e/aawv7wh9nrna1smj0iqk81y58y55a4tu/Е-04-Г%20(рус).pdf (дата обращения: 13.12.2026).",
    "3. Django Software Foundation. Getting started with Django [Электронный ресурс]. — URL: https://www.djangoproject.com/start/ (дата обращения: 13.12.2026).",
    "4. Google. Structured Outputs in the Gemini API [Электронный ресурс]. — URL: https://blog.google/innovation-and-ai/technology/developers-tools/gemini-api-structured-outputs/ (дата обращения: 13.12.2026).",
    "5. Niklas von Hertzen. html2canvas documentation [Электронный ресурс]. — URL: https://html2canvas.hertzen.com/documentation (дата обращения: 13.12.2026).",
    "6. Microsoft. Playwright for Python: Screenshots and downloads [Электронный ресурс]. — URL: https://playwright.dev/python/ (дата обращения: 13.12.2026).",
]
for s in sources: p(s, indent=False, space_after=5)

# 21. Appendix A
page_break(); p("Приложение А", bold=True, align=WD_ALIGN_PARAGRAPH.CENTER, indent=False)
p("Структура и ключевые файлы проекта", bold=True, align=WD_ALIGN_PARAGRAPH.CENTER, indent=False)
add_table(["Путь", "Назначение"], [
    ("config/settings.py", "Настройки Django, SQLite, static, переменные окружения"),
    ("config/urls.py", "Корневая маршрутизация"),
    ("menu_ai/views.py", "Главная страница и API генерации/сохранения"),
    ("menu_ai/generator.py", "Локальные данные, Gemini-промпт, валидация и расчёты"),
    ("menu_ai/models.py", "Модель сохранённого меню"),
    ("templates/menu_ai/home.html", "Структура главной страницы и формы"),
    ("static/menu_ai/app.js", "Сценарий, корзина, анимация, макет, экспорт"),
    ("static/menu_ai/site.css", "Оформление, адаптивность, reduced motion"),
    ("requirements.txt", "Зависимости Python"),
], [7.0, 9.0], 11)
p("Секретные значения в отчёт не включены. Ключ языковой модели должен храниться в переменной окружения LLM_API_KEY или GEMINI_API_KEY; SECRET_KEY также читается из переменной окружения. Локальное значение настройки предназначено только для разработки.")

# 22. Appendix B
page_break(); p("Приложение Б", bold=True, align=WD_ALIGN_PARAGRAPH.CENTER, indent=False)
p("Протокол контрольного запуска", bold=True, align=WD_ALIGN_PARAGRAPH.CENTER, indent=False)
add_table(["Параметр", "Значение"], [
    ("Дата", "13 декабря 2026 года"),
    ("Адрес", "http://127.0.0.1:8000/"),
    ("Браузер", "Google Chrome, управление через Playwright"),
    ("Экран", "1440 × 1000; мобильный 390 × 844"),
    ("Категория", "Боулы"),
    ("Фильтр", "Веган"),
    ("Маржа / бюджет", "70 % / 3 000 ₸"),
    ("Результат", "Матча-боул «Медеу»: 790 ₸; 2 600 ₸; 69,6 %; 1 810 ₸"),
    ("Экспорт", "menu-a4.png, 1520 × 1800 пикселей"),
], [5.2, 10.8], 11)
p("Контрольные изображения сохранены в каталоге report/screenshots. В документ встроены десять реальных кадров работающего сайта. Дополнительно сохранён фактически скачанный PNG-макет 11_exported_menu.png.")
p("Перед сдачей требуется заполнить поля титульного листа, при необходимости указать официальное наименование вида работы по требованиям преподавателя, повторно проверить PDF-печать и добавить отдельный кадр декоративного чека после исправления его видимости.")

# Metadata and save
doc.core_properties.title = "Отчёт о разработке веб-приложения MenuMaster"
doc.core_properties.subject = "Учебный проект MenuMaster"
doc.core_properties.author = "____________________________"
doc.core_properties.keywords = "MenuMaster, Django, генератор меню, себестоимость, маржа"
OUT.parent.mkdir(parents=True, exist_ok=True)
doc.save(OUT)
print(OUT)
