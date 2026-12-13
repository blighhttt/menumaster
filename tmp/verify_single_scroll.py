import json
from pathlib import Path
from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "report" / "screenshots"
OUT.mkdir(parents=True, exist_ok=True)
BASE = "http://127.0.0.1:8011/"


def screenshot(page, name, locator=None):
    path = OUT / name
    if locator:
        locator.screenshot(path=str(path), animations="disabled")
    else:
        page.screenshot(path=str(path), full_page=False, animations="disabled")


with sync_playwright() as p:
    browser = p.chromium.launch(
        executable_path=r"C:\Program Files\Google\Chrome\Application\chrome.exe",
        headless=True,
        args=["--no-sandbox", "--disable-gpu"],
    )
    page = browser.new_page(viewport={"width": 1440, "height": 1000}, device_scale_factor=1)
    page.goto(BASE, wait_until="networkidle")
    page.evaluate("localStorage.clear(); sessionStorage.clear()")
    page.reload(wait_until="networkidle")
    page.evaluate("scrollTo(0, 0)")
    screenshot(page, "scroll_01_hero_cupcake.png")
    assert page.locator(".mascot-welcome img").get_attribute("src").endswith("cupcake-mascot.png")

    page.locator(".wizard-start").click()
    page.locator("select[name=venue]").select_option(label="Современное кафе & Матча-бар")
    expected = ["Матча и авторские напитки", "Боулы", "Десерты", "Свежая выпечка", "Основные блюда"]
    actual = page.locator("select[name=category] option").all_inner_texts()[1:]
    assert actual == expected, actual
    page.locator("select[name=category]").evaluate("el => el.size = 6")
    screenshot(page, "scroll_02_matcha_categories.png", page.locator("#generator-form"))
    page.locator("select[name=category]").evaluate("el => el.size = 0")
    screenshot(page, "scroll_03_plate_chicken.png", page.locator("#caesar-story"))

    page.locator("select[name=vibe]").select_option(label="Лёгкий ЗОЖ и баланс")
    page.locator("select[name=category]").select_option(label="Боулы")
    screenshot(page, "scroll_04_plate_romaine.png", page.locator("#caesar-story"))
    page.locator("textarea[name=prompt]").fill("веганский боул с киноа до 3000 тенге")
    page.locator("input[name=margin]").fill("70")
    page.locator("input[name=budget]").fill("3000")
    page.locator("input[name=filters][value='веган']").check()
    with page.expect_response(lambda r: "/api/generate/" in r.url) as response_info:
        page.locator("#generate-btn").click()
    response = response_info.value
    assert response.ok
    page.wait_for_selector(".dish-card")
    screenshot(page, "scroll_05_plate_generated.png", page.locator("#caesar-story"))
    page.locator(".dish-card").first.locator("summary").click()
    page.locator(".dish-card").first.locator(".cart-toggle").click()
    assert page.locator("#cart-items .cart-row").count() == 1
    page.locator(".template-tab[data-template=esentai]").click()
    page.locator(".to-export").click()
    page.wait_for_timeout(900)
    assert page.locator("body").evaluate("el => el.classList.contains('final-menu-active')")
    page.evaluate("document.body.classList.add('final-menu-active')")
    receipt = page.locator(".final-session-receipt")
    assert receipt.is_visible()
    assert receipt.locator("text=Сессия № 40").count() == 1
    screenshot(page, "scroll_06_final_menu_receipt.png", page.locator(".final-stage"))

    # Category reset/preservation and return upward.
    page.locator("select[name=venue]").select_option(label="Восточное кафе / Нео-Восток")
    assert page.locator("select[name=category]").input_value() == ""
    page.locator("select[name=category]").select_option(label="Восточные десерты")
    page.locator("select[name=venue]").select_option(label="Авторская пекарня-кондитерская")
    assert page.locator("select[name=category]").input_value() == ""
    page.locator("select[name=category]").select_option(label="Десерты")
    page.locator("select[name=venue]").select_option(label="Крафтовый фастфуд & Бургерная")
    assert page.locator("select[name=category]").input_value() == "Десерты"
    page.locator("#concept").scroll_into_view_if_needed()
    assert page.locator("#dishes").is_visible() and page.locator("#design").is_visible()
    assert page.locator("#caesar-story [data-ingredient]").count() == 5

    # Failed generation must not add croutons or advance.
    error_page = browser.new_page(viewport={"width": 1280, "height": 900})
    error_page.route("**/api/generate/", lambda route: route.fulfill(status=400, content_type="application/json", body='{"error":"Тестовая ошибка генерации"}'))
    error_page.goto(BASE, wait_until="networkidle")
    error_page.locator("select[name=venue]").select_option(label="Современное кафе & Матча-бар")
    error_page.locator("select[name=vibe]").select_option(label="Утренний дзен и эстетика")
    error_page.locator("select[name=category]").select_option(label="Боулы")
    error_page.locator("#generate-btn").click()
    error_page.wait_for_selector(".soft-warning")
    assert "Тестовая ошибка" in error_page.locator(".soft-warning").inner_text()
    assert not error_page.locator("[data-ingredient=croutons]").evaluate("el => el.classList.contains('is-visible')")
    assert error_page.evaluate("location.hash") != "#dishes"

    # Mobile and reduced-motion paths.
    mobile = browser.new_page(viewport={"width": 390, "height": 844}, device_scale_factor=1)
    mobile.goto(BASE, wait_until="networkidle")
    mobile.locator(".wizard-start").click()
    mobile.locator("select[name=venue]").select_option(label="Современное кафе & Матча-бар")
    assert mobile.locator("#caesar-story").bounding_box()["width"] <= 110
    assert mobile.evaluate("document.documentElement.scrollWidth <= document.documentElement.clientWidth")
    screenshot(mobile, "scroll_07_mobile.png")

    reduced = browser.new_page(viewport={"width": 1280, "height": 900}, reduced_motion="reduce")
    reduced.goto(BASE, wait_until="networkidle")
    reduced.locator("select[name=venue]").select_option(label="Современное кафе & Матча-бар")
    reduced.locator("select[name=vibe]").select_option(label="Утренний дзен и эстетика")
    assert reduced.locator(".caesar-scene").evaluate("el => getComputedStyle(el).animationName") == "none"

    result = {
        "matcha_categories": actual,
        "generated_status": response.status,
        "cart_rows": page.locator("#cart-items .cart-row").count(),
        "receipt_visible": receipt.is_visible(),
        "mobile_no_horizontal_overflow": mobile.evaluate("document.documentElement.scrollWidth <= document.documentElement.clientWidth"),
        "reduced_motion_animation": reduced.locator(".caesar-scene").evaluate("el => getComputedStyle(el).animationName"),
    }
    (ROOT / "report" / "single_scroll_test.json").write_text(json.dumps(result, ensure_ascii=False, indent=2), encoding="utf-8")
    browser.close()
