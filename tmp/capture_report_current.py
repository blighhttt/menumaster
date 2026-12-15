from pathlib import Path
from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "report" / "screenshots"
OUT.mkdir(parents=True, exist_ok=True)
BASE = "http://127.0.0.1:8011/"

UTILITY_CSS = r"""
*{box-sizing:border-box}body{margin:0;background:#FAF7F2;color:#2D312E;font-family:Arial,sans-serif}.font-serif{font-family:Georgia,serif}.max-w-7xl{max-width:1280px}.max-w-3xl{max-width:768px}.mx-auto{margin-left:auto;margin-right:auto}.px-5{padding-left:20px;padding-right:20px}.py-20{padding-top:80px;padding-bottom:80px}.py-16{padding-top:64px;padding-bottom:64px}.mt-3{margin-top:12px}.mt-4{margin-top:16px}.mt-6{margin-top:24px}.mt-7{margin-top:28px}.mt-8{margin-top:32px}.mt-24{margin-top:96px}.p-6{padding:24px}.gap-3{gap:12px}.gap-5{gap:20px}.gap-8{gap:32px}.gap-10{gap:40px}.grid{display:grid}.flex{display:flex}.inline-flex{display:inline-flex}.items-center{align-items:center}.justify-between{justify-content:space-between}.text-center{text-align:center}.text-lg{font-size:18px}.text-sm{font-size:14px}.text-5xl{font-size:48px;line-height:1.05}.text-ink\/65{color:#2d312ea6}.text-ink\/50{color:#2d312e80}.text-ink\/55{color:#2d312e8c}.text-ink\/70{color:#2d312eb3}.text-leaf{color:#7C9A82}.text-white{color:white}.bg-ink{background:#2D312E}.bg-sage{background:#DCE7DC}.rounded-full{border-radius:999px}.rounded-3xl{border-radius:24px}.rounded-\[2rem\]{border-radius:32px}.w-full{width:100%}.space-y-4>*+*{margin-top:16px}.min-h-screen{min-height:100vh}.sticky{position:sticky}.top-0{top:0}.z-30{z-index:30}.h-\[76px\]{height:76px}.border-b{border-bottom:1px solid #ffffff99}.bg-oat\/80{background:#faf7f2e8}.hidden{display:none}.font-semibold{font-weight:600}.text-2xl{font-size:24px}.px-4{padding-left:16px;padding-right:16px}.py-2{padding-top:8px;padding-bottom:8px}.px-5{padding-left:20px;padding-right:20px}.py-2\.5{padding-top:10px;padding-bottom:10px}.px-7{padding-left:28px;padding-right:28px}.py-4{padding-top:16px;padding-bottom:16px}.border{border:1px solid #2d312e26}.bg-\[\#f1eee8\]{background:#f1eee8}.text-\[3\.5rem\]{font-size:56px}.leading-\[\.92\]{line-height:.92}.md\:col-span-2{grid-column:span 2}.sm\:grid-cols-2{grid-template-columns:repeat(2,minmax(0,1fr))}.filter-grid label{background:#faf7f2;padding:9px;border-radius:9px}.poster-tabs{line-height:2}.final-stage{margin-left:auto;margin-right:auto}button,a{font:inherit}button{cursor:pointer}header nav{display:flex}.hero-scroll{grid-template-columns:1fr 1fr}.section-heading{margin-bottom:24px}#generator-form{grid-template-columns:1fr 1fr}.dish-card{max-width:850px}.long-results{max-width:930px;margin-left:auto;margin-right:auto}.menu-cart{max-width:930px}.footer-kami{font-family:Georgia,serif}@media(min-width:768px){.md\:flex{display:flex}.md\:text-\[5\.6rem\]{font-size:89px}.md\:p-8{padding:32px}}@media(max-width:700px){.hero-scroll,#generator-form{grid-template-columns:1fr}.md\:col-span-2{grid-column:auto}}
"""


def prepare(page):
    page.goto(BASE, wait_until="domcontentloaded")
    page.add_style_tag(content=UTILITY_CSS)
    page.wait_for_timeout(700)


with sync_playwright() as p:
    browser = p.chromium.launch(
        executable_path=r"C:\Program Files\Google\Chrome\Application\chrome.exe",
        headless=True,
        args=["--no-sandbox", "--disable-gpu"],
    )
    page = browser.new_page(viewport={"width": 1440, "height": 1000}, device_scale_factor=1.25)
    prepare(page)
    page.evaluate("localStorage.clear();sessionStorage.clear();scrollTo(0,0)")
    page.screenshot(path=str(OUT / "report_01_home.png"), animations="disabled")

    page.locator(".wizard-start").click()
    page.locator("select[name=venue]").select_option(label="Современное кафе & Матча-бар")
    page.locator("select[name=vibe]").select_option(label="Лёгкий ЗОЖ и баланс")
    page.locator("select[name=category]").evaluate("el => el.size=6")
    page.locator("#setup").scroll_into_view_if_needed()
    page.wait_for_timeout(300)
    page.locator("#generator-form").screenshot(path=str(OUT / "report_02_matcha_categories.png"), animations="disabled")
    page.locator("select[name=category]").evaluate("el => el.size=0")
    page.locator("select[name=category]").select_option(label="Боулы")
    page.locator("textarea[name=prompt]").fill("веганский боул с киноа до 3000 тенге")
    page.locator("input[name=margin]").fill("70")
    page.locator("input[name=budget]").fill("3000")
    page.locator("input[name=filters][value='веган']").check()
    page.locator("#generate-btn").click()
    page.wait_for_selector(".dish-card", timeout=70000)
    page.locator("#dishes").scroll_into_view_if_needed()
    page.wait_for_timeout(500)
    page.locator("#results").screenshot(path=str(OUT / "report_03_generation.png"), animations="disabled")

    card = page.locator(".dish-card").first
    card.locator("summary").click()
    page.wait_for_timeout(250)
    card.screenshot(path=str(OUT / "report_04_economics.png"), animations="disabled")
    card.locator(".cart-toggle").click()
    page.locator("#cart").screenshot(path=str(OUT / "report_05_cart.png"), animations="disabled")

    page.locator(".template-tab[data-template=esentai]").click()
    page.evaluate("document.body.classList.add('final-menu-active')")
    page.wait_for_timeout(600)
    page.locator(".final-stage").screenshot(path=str(OUT / "report_06_final_menu.png"), animations="disabled")

    browser.close()
