import json
from pathlib import Path
from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "report" / "screenshots"
OUT.mkdir(parents=True, exist_ok=True)


def shot(page, name, locator=None):
    path = OUT / name
    if locator:
        locator.screenshot(path=str(path), animations="disabled")
    else:
        page.screenshot(path=str(path), full_page=False, animations="disabled")


with sync_playwright() as p:
    browser = p.chromium.launch(
        executable_path=r"C:\Program Files\Google\Chrome\Application\chrome.exe",
        headless=True,
        args=[
            "--no-sandbox", "--disable-gpu", "--disable-software-rasterizer",
            "--disable-dev-shm-usage", "--disable-features=UseSkiaRenderer,Vulkan",
        ],
    )
    page = browser.new_page(viewport={"width": 1440, "height": 1000}, device_scale_factor=1.25)
    page.goto("http://127.0.0.1:8000/", wait_until="networkidle")
    page.evaluate("localStorage.clear(); sessionStorage.clear()")
    page.reload(wait_until="networkidle")
    page.evaluate("window.scrollTo(0, 0)")
    page.wait_for_timeout(500)
    shot(page, "01_home.png")

    page.locator(".wizard-start").click()
    page.wait_for_timeout(700)
    page.locator("select[name=venue]").select_option(label="Современное кафе & Матча-бар")
    page.locator("select[name=venue]").dispatch_event("change")
    page.wait_for_timeout(700)
    shot(page, "02_concept_chicken.png")

    page.locator("select[name=vibe]").select_option(label="Лёгкий ЗОЖ и баланс")
    page.wait_for_timeout(700)
    shot(page, "03_concept_romaine.png")

    page.locator("select[name=category]").select_option(label="Боулы")
    page.locator("textarea[name=prompt]").fill("веганский боул с киноа до 3000 тенге")
    page.locator("input[name=margin]").fill("70")
    page.locator("input[name=budget]").fill("3000")
    page.locator("input[name=filters][value='веган']").check()
    page.locator("#generate-btn").click()
    page.wait_for_selector(".dish-card", timeout=70000)
    page.wait_for_timeout(900)
    shot(page, "04_generation_results.png")

    first_card = page.locator(".dish-card").first
    first_card.locator("details").click()
    page.wait_for_timeout(400)
    shot(page, "05_dish_economics.png", first_card)
    example = {
        "card_text": first_card.inner_text(),
        "rows": first_card.locator(".economy-table tbody tr").all_inner_texts(),
    }

    first_card.locator(".cart-toggle").click()
    page.wait_for_timeout(500)
    shot(page, "06_cart.png", page.locator("#dishes"))

    page.locator("button[data-step=design]").click()
    page.wait_for_timeout(900)
    shot(page, "07_design.png")

    page.locator("button[data-template=esentai]").click()
    page.wait_for_timeout(500)
    page.locator("button[data-step=export]").click()
    page.wait_for_timeout(1100)
    page.locator("#design").scroll_into_view_if_needed()
    page.wait_for_timeout(500)
    shot(page, "08_ready_menu_receipt.png")
    page.locator("#export").scroll_into_view_if_needed()
    page.wait_for_timeout(500)
    shot(page, "09_export_controls.png")

    receipt = page.locator("#final-receipt")
    example["receipt_state"] = {
        "count": receipt.count(),
        "opacity": receipt.evaluate("el => getComputedStyle(el).opacity") if receipt.count() else None,
        "box": receipt.bounding_box() if receipt.count() else None,
    }
    with page.expect_download(timeout=30000) as download_info:
        page.locator("#download-menu").click()
    download = download_info.value
    download.save_as(str(OUT / "11_exported_menu.png"))
    example["download_suggested_filename"] = download.suggested_filename

    mobile = browser.new_page(viewport={"width": 390, "height": 844}, device_scale_factor=1)
    mobile.goto("http://127.0.0.1:8000/#concept", wait_until="networkidle")
    mobile.evaluate("localStorage.clear(); sessionStorage.clear()")
    mobile.reload(wait_until="networkidle")
    mobile.locator(".wizard-start").click()
    mobile.wait_for_timeout(700)
    shot(mobile, "10_mobile_concept.png")

    (ROOT / "report" / "run_result.json").write_text(json.dumps(example, ensure_ascii=False, indent=2), encoding="utf-8")
    browser.close()
