"""A self-contained menu generator with Almaty-inspired recipes."""
import random
import json
import urllib.request
import re
from decimal import Decimal

RECIPES = {
 "drinks": [("Матча-латте с мёдом предгорий", "Церемониальная матча, шёлковое овсяное молоко и капля цветочного мёда из предгорий Заилийского Алатау.",2400,"280 мл · 148 ккал · Б 5 / Ж 6 / У 19"),("Облепиховый юдзу-тоник","Яркая облепиха, цитрусовый юдзу и холодный тоник — маленькое лето даже в январе.",2200,"320 мл · 96 ккал · Б 1 / Ж 0 / У 23"),("Раф «Панфилов» с кардамоном","Нежный сливочный раф с ванилью и кардамоном для медленных прогулок по старому центру.",2100,"250 мл · 214 ккал · Б 4 / Ж 15 / У 18"),("Колд-брю «Терренкур»","Выдержанный 18 часов колд-брю с нотами тёмного шоколада и прохладой горных троп.",1900,"300 мл · 8 ккал · Б 0 / Ж 0 / У 2")],
 "mains": [("Бенедикт с форелью Большого Алматинского озера","Яйца пашот, слабосолёная форель, воздушный голландез и хрустящий тартин. Бранч с видом на горы.",5600,"320 г · 486 ккал · Б 28 / Ж 29 / У 31"),("Гречотто с белыми грибами и талганом","Кремовая гречка, лесные грибы, пармезан и щепотка талгана — знакомый вкус в новом городском ритме.",4900,"340 г · 398 ккал · Б 16 / Ж 14 / У 53"),("Куырдак из ягнёнка slow brunch","Томлёный ягнёнок, молодая картошка и соус из печёного чеснока — уютная интерпретация классики.",6200,"380 г · 542 ккал · Б 32 / Ж 30 / У 38")],
 "bowls": [("Боул «Яблоневый сад»","Киноа, печёная тыква, зелёное яблоко, руккола и тахини с лимоном — баланс весеннего Алматы.",4200,"360 г · 412 ккал · Б 14 / Ж 18 / У 48"),("Тёплый боул с кониной и курагой","Нежная конина, булгур, сладкая курага и пряный йогурт — степные акценты в городской тарелке.",5200,"390 г · 476 ккал · Б 29 / Ж 14 / У 55"),("Матча-боул «Медеу»","Густой смузи на банане и матче, домашняя гранола, ягоды и хрустящий миндаль.",3900,"320 г · 368 ккал · Б 12 / Ж 11 / У 56")],
 "desserts": [("Медовик «Золотой Тянь-Шань»","Тонкие коржи с кремом из сметаны и мёдом предгорий. Воздушный и по-домашнему щедрый.",2600,"145 г · 392 ккал · Б 6 / Ж 21 / У 47"),("Тарт с инжиром и розмарином","Хрустящая миндальная основа, спелый инжир и лёгкий крем с ароматом розмарина.",2800,"130 г · 318 ккал · Б 5 / Ж 17 / У 38"),("Чизкейк «Алматинский апрель»","Нежный баскский чизкейк с соусом из местной клубники и лепестками съедобных цветов.",2900,"150 г · 421 ккал · Б 8 / Ж 28 / У 34")],
 "bakery": [("Круассан с куртом и зелёным луком","Слоёный круассан с солоноватым куртом и ароматом молодого лука — неожиданно по-алматински.",1900,"125 г · 344 ккал · Б 11 / Ж 19 / У 33"),("Синнабон с яблоком апорт","Тёплая булочка с корицей, карамельным яблоком и сливочной глазурью.",2200,"170 г · 462 ккал · Б 7 / Ж 18 / У 68"),("Тартин с талганом","Долгая ферментация, золотистая корка и ореховый аромат обжаренного ячменя.",1600,"110 г · 248 ккал · Б 9 / Ж 4 / У 44")],
 "pizza": [("Неаполитана «Медеу» с грушей","Воздушный борт, горгонзола, груша и местный мёд. Сладкое, солёное и дымное.",5200,"420 г · 694 ккал · Б 25 / Ж 27 / У 82"),("Пицца «Зелёный базар»","Томатная основа, страчателла, базилик и сезонные овощи с утреннего базара.",4800,"400 г · 638 ккал · Б 24 / Ж 23 / У 79")],
 "burgers": [("Бургер «Кок-Тобе» с кониной","Сочная котлета из конины, выдержанный чеддер, луковый джем и булочка бриошь.",5400,"360 г · 712 ккал · Б 35 / Ж 38 / У 54"),("Грибной smash с талгановой булочкой","Две тонкие котлеты, жареные вешенки, соус из печёного чеснока и мягкая булочка.",4900,"340 г · 658 ккал · Б 28 / Ж 32 / У 61")],
 "sushi": [("Ролл «Иле-Алатау» с форелью","Свежая форель, авокадо, огурец и сливочный сыр с ярким соусом из облепихи.",4600,"280 г · 386 ккал · Б 18 / Ж 14 / У 47"),("Поке «Тянь-Шань» с лососем","Лосось, рис, эдамаме, маринованная редька и соус понзу с цитрусовой нотой.",5800,"390 г · 512 ккал · Б 28 / Ж 19 / У 57")]
}
CATEGORY_MAP={"Матча и авторские напитки":"drinks","Основные блюда":"mains","Боулы":"bowls","Десерты":"desserts","Свежая выпечка":"bakery","Неаполитанская/авторская пицца":"pizza","Крафтовые бургеры":"burgers","Суши и роллы":"sushi"}
RECIPES.update({
 "eastern_meze": [("Хумус «Зелёный базар» с тёплой лепёшкой", "Шёлковый хумус из нута с зелёным маслом, кедровыми орешками и ещё тёплой лепёшкой из печи.", 3200, "240 г · 362 ккал · Б 13 / Ж 17 / У 38"), ("Мезе-трио: мухаммара, лабне, баклажан", "Три ярких дипа: орехово-перечная мухаммара, нежный лабне и дымный баклажан. Подаём с хрустящей питой.", 4600, "300 г · 428 ккал · Б 15 / Ж 23 / У 39"), ("Долма с соусом из мацони и мяты", "Виноградные листья с пряным рисом и зеленью, прохладный мацони и свежая мята.", 3900, "260 г · 318 ккал · Б 9 / Ж 12 / У 43")],
 "eastern_mains": [("Плов «Шёлковый путь» с казы", "Рассыпчатый рис, нежная морковь, барбарис и тонкие ломтики казы — праздничный аромат в каждой ложке.", 5900, "380 г · 624 ккал · Б 27 / Ж 26 / У 69"), ("Самса из тандыра с ягнёнком", "Слоёное тесто с золотой корочкой, сочный ягнёнок, зира и чёрный кунжут прямо из тандыра.", 2400, "190 г · 482 ккал · Б 18 / Ж 27 / У 42"), ("Манты с тыквой и кониной", "Тонкое тесто, сочная начинка из конины и сладкой тыквы, подача с пряным сливочным соусом.", 4800, "320 г · 514 ккал · Б 24 / Ж 19 / У 61")],
 "eastern_tea": [("Чай «Ташкентский вечер»", "Чёрный чай с лимоном, мятой и лёгкой сладостью сухофруктов — согревающая пауза в ритме города.", 1800, "450 мл · 62 ккал · Б 1 / Ж 0 / У 15"), ("Пряный чай с шафраном и фисташкой", "Ароматный чай с шафраном, кардамоном и облаком молока, украшенный дроблёной фисташкой.", 2200, "350 мл · 118 ккал · Б 4 / Ж 5 / У 15")],
 "eastern_desserts": [("Пахлава с фисташкой и мёдом", "Тончайшие слои теста, щедрая фисташковая начинка и капля ароматного мёда.", 2600, "120 г · 426 ккал · Б 7 / Ж 24 / У 48"), ("Чак-чак с цветочным мёдом", "Воздушные золотистые кусочки теста в цветочном мёде — знакомая сладость в изящной подаче.", 1900, "110 г · 396 ккал · Б 6 / Ж 14 / У 61"), ("Финиковый баскский чизкейк", "Нежная сливочная текстура, карамельные финики и щепотка морской соли.", 2900, "145 г · 438 ккал · Б 8 / Ж 27 / У 42")],
 "fastfood_snacks": [("Крафт-комбо «Большой город»", "Сочный smash-бургер, картофель с паприкой и домашний лимонад — сытный городской перерыв.", 6900, "520 г · 884 ккал · Б 34 / Ж 42 / У 88"), ("Стрит-фри с сырным соусом и джусаем", "Хрустящий картофель, тягучий сырный соус и пикантный акцент джусая — знакомый снек с местным характером.", 3200, "260 г · 496 ккал · Б 12 / Ж 28 / У 51"), ("Куриные байтсы в панировке с талганом", "Нежное куриное филе в золотистой хрустящей корочке с талганом, подаётся с соусом из печёного перца.", 3600, "240 г · 442 ккал · Б 29 / Ж 19 / У 38")],
})
RECIPES["drinks"].extend([("Фисташковый матча-клауд", "Яркая матча, холодное овсяное молоко и лёгкая фисташковая пена — свежий фаворит для прогулки по Есентаю.", 2700, "300 мл · 176 ккал · Б 6 / Ж 8 / У 20"), ("Эспрессо-тоник с яблоком апорт", "Двойной эспрессо, цитрусовый тоник и тонкая нота местного яблока — бодрый городской аперитив.", 2300, "280 мл · 74 ккал · Б 1 / Ж 0 / У 17")])
RECIPES["mains"].extend([("Тартин с авокадо, лабне и зелёным маслом", "Поджаренный хлеб на закваске, нежный лабне, спелое авокадо и яркое масло из сезонной зелени.", 4300, "290 г · 382 ккал · Б 13 / Ж 20 / У 37"), ("Ризотто с печёной свёклой и козьим сыром", "Кремовый рис арборио, сладкая печёная свёкла и свежий козий сыр с хрустящими семенами.", 5100, "330 г · 448 ккал · Б 15 / Ж 18 / У 57")])
RECIPES["burgers"].extend([("Smash-бургер «Панфилов»", "Две румяные котлеты, чеддер, маринованный огурец и фирменный соус в мягкой булочке бриошь.", 5200, "350 г · 726 ккал · Б 32 / Ж 39 / У 59"), ("Бургер с хрустящей курицей и мятным slaw", "Сочная курица в тонкой корочке, капустный slaw и прохладный мятный соус в картофельной булочке.", 4700, "330 г · 648 ккал · Б 30 / Ж 28 / У 63")])
CATEGORY_MAP.update({"Мезе и восточные закуски":"eastern_meze","Плов и восточные блюда":"eastern_mains","Авторские чаи":"eastern_tea","Восточные десерты":"eastern_desserts","Снеки и комбо-наборы":"fastfood_snacks"})

INGREDIENT_HINTS = (
    (("апорт", "яблок"), "алматинским апортом", "апорт и садовые яблоки"),
    (("кориц",), "корицей", "корицу"),
    (("вишн", "черешн"), "вишнёвым соусом", "вишнёвый соус"),
    (("тыкв",), "тыквой", "тыкву"), (("инжир",), "инжиром", "инжир"),
    (("фисташ",), "фисташкой", "фисташку"), (("шоколад", "какао"), "шоколадом", "шоколад"),
    (("матч",), "матчей", "матчу"), (("облепих",), "облепихой", "облепиху"),
    (("конин",), "кониной", "конину"), (("лосос", "форел"), "форелью", "форель"),
    (("гриб",), "лесными грибами", "лесные грибы"), (("мят",), "мятой", "мяту"),
    (("мёд", "мед"), "мёдом", "мёд"), (("груш",), "грушей", "грушу"),
)

KAMI_SPECIAL = (
    "Тёплая тарталетка «Секрет Ками»",
    "Хрустящая тарталетка с кремом из белого шоколада, алматинским апортом и корицей. Маленькая сладкая пауза, созданная с любовью.",
    2800,
    "145 г · 386 ккал · Б 6 / Ж 19 / У 48",
)

def _prompt_ingredients(prompt):
    lowered = prompt.lower()
    return [(title, display) for tokens, title, display in INGREDIENT_HINTS if any(token in lowered for token in tokens)]

CATEGORY_MAP = {
    "Матча и авторские напитки": "drinks", "Боулы": "bowls", "Десерты": "desserts",
    "Свежая выпечка": "bakery", "Основные блюда": "mains",
    "Плов и восточные блюда": "eastern_mains", "Мезе и восточные закуски": "eastern_meze",
    "Авторские чаи": "eastern_tea", "Восточные десерты": "eastern_desserts",
    "Свежая выпечка (лепёшки, самса, катлама)": "eastern_mains",
    "Крафтовые бургеры": "burgers", "Снеки и комбо-наборы": "fastfood_snacks",
    "Авторские напитки и лимонады": "drinks", "Суши и роллы": "sushi",
    "Неаполитанская / авторская пицца": "pizza",
}

VENUE_CATEGORIES = {
    "Современное кафе & Матча-бар": ["Матча и авторские напитки", "Боулы", "Десерты", "Свежая выпечка", "Основные блюда"],
    "Восточное кафе / Нео-Восток": ["Плов и восточные блюда", "Мезе и восточные закуски", "Авторские чаи", "Восточные десерты", "Свежая выпечка (лепёшки, самса, катлама)"],
    "Крафтовый фастфуд & Бургерная": ["Крафтовые бургеры", "Снеки и комбо-наборы", "Авторские напитки и лимонады", "Десерты"],
    "Авторская пекарня-кондитерская": ["Свежая выпечка", "Десерты", "Матча и авторские напитки", "Авторские чаи"],
    "Городское фьюжн-бистро (суши / боулы / пицца)": ["Суши и роллы", "Неаполитанская / авторская пицца", "Боулы", "Основные блюда", "Авторские напитки и лимонады"],
}

def _prompt_category(prompt, current_key):
    lowered = prompt.lower()
    if any(word in lowered for word in ("бургер", "бургерн", "котлет")): return "burgers"
    if any(word in lowered for word in ("пицц", "пепперони")): return "pizza"
    if any(word in lowered for word in ("десерт", "торт", "тарт", "пирог", "сладк")): return "desserts"
    if any(word in lowered for word in ("чай", "матча", "кофе", "латте", "напиток")): return "eastern_tea" if "чай" in lowered else "drinks"
    if any(word in lowered for word in ("мезе", "хумус", "долм", "закуск")): return "eastern_meze"
    if any(word in lowered for word in ("плов", "манты", "самс", "куырдак")): return "eastern_mains"
    if any(word in lowered for word in ("боул", "поке")): return "bowls"
    if any(word in lowered for word in ("восточ", "мезе", "хумус", "плов", "самс")) and current_key in ("drinks", "mains"):
        return "eastern_tea" if current_key == "drinks" else "eastern_mains"
    if any(word in lowered for word in ("фастфуд", "street food", "навынос")) and current_key in ("drinks", "mains"):
        return "fastfood_snacks"
    return current_key

def _constraints(prompt, filters=()):
    text = " ".join([prompt, *filters]).lower()
    budget = re.search(r"(?:до|не дороже|бюджет\D{0,8})(\d[\d ]{2,})", text)
    return {
        "vegan": "веган" in text, "vegetarian": "вегетариан" in text,
        "sugar_free": "без сахара" in text, "gluten_free": "без глютена" in text,
        "lactose_free": "без лактоз" in text, "nut_free": "без орех" in text,
        "spicy": "остр" in text, "halal": "халал" in text,
        "budget": int(budget.group(1).replace(" ", "")) if budget else None,
    }


def _ingredient_rows(name, key, constraints, prompt=""):
    base = [("Основной продукт", "180 г", 480), ("Овощи и зелень", "90 г", 220), ("Соус и специи", "45 г", 150)]
    if key in ("drinks", "eastern_tea"): base = [("Основа напитка", "250 мл", 260), ("Фрукты / специи", "45 г", 180), ("Лёд и декор", "60 г", 60)]
    if key in ("desserts", "eastern_desserts", "bakery"): base = [("Основа", "120 г", 300), ("Крем / начинка", "70 г", 280), ("Декор", "20 г", 100)]
    if constraints["vegan"] or constraints["vegetarian"]:
        plant = "Грибная котлета из вешенок и фасоли" if key == "burgers" else "Растительная основа"
        base[0] = (plant, "180 г", 420)
    if constraints["spicy"]:
        base[-1] = ("Острый соус с красным чили", "45 г", 150)
    return [{"name": n, "amount": amount, "purchase_price": cost} for n, amount, cost in base]


def _apply_food_constraints(name, desc, key, rules, prompt, index):
    """Make dietary filters part of the dish itself, not merely its tags."""
    plant_names = {
        "burgers": "Грибной бургер",
        "sushi": "Овощной ролл",
        "eastern_mains": "Овощное восточное блюдо",
        "fastfood_snacks": "Растительный стрит-фуд",
        "mains": "Блюдо с грибами и овощами",
        "bowls": "Овощной боул",
        "pizza": "Овощная пицца",
    }
    if rules["vegan"] or rules["vegetarian"]:
        base = plant_names.get(key, name)
        variants = ("с вешенками", "с печёным перцем", "с баклажаном")
        name = f"{base} {variants[index % len(variants)]}"
        if key == "burgers" and "гриб" in prompt.lower():
            name = f"Грибной бургер {variants[index % len(variants)]}"
        desc = ("Растительная основа, сезонные овощи, свежая зелень и ароматные специи "
                "собраны без мяса и рыбы.")
        if rules["vegan"]:
            desc += " Соус и остальные компоненты также без продуктов животного происхождения."
    if rules["spicy"]:
        if not name.lower().startswith("остр"):
            name = "Острый " + name[0].lower() + name[1:]
        desc += " Красный чили и острый перечный соус дают заметную, сбалансированную остроту."
    return name, desc


def _icon_type(key):
    return {"drinks":"drink","eastern_tea":"drink","bowls":"bowl","sushi":"sushi","pizza":"pizza","burgers":"burger","desserts":"dessert","eastern_desserts":"dessert","bakery":"bakery","eastern_mains":"main"}.get(key, "main")


def generate_items(category, count=3, season="", vibe="", venue="", prompt="", inspiration=False,
                   filters=None, target_margin=70, budget=None, exclude=None):
    key=CATEGORY_MAP.get(category,"mains")
    if "Восточное кафе" in venue:
        key={"drinks":"eastern_tea","mains":"eastern_mains","desserts":"eastern_desserts"}.get(key,key)
    elif "Крафтовый фастфуд" in venue and key=="drinks":
        key="fastfood_snacks"
    dishes=RECIPES.get(key, RECIPES["mains"])
    exclude = set(exclude or [])
    pool = [dish for dish in dishes if dish[0] not in exclude] or dishes
    selected=[KAMI_SPECIAL] if inspiration else random.SystemRandom().sample(pool,k=min(max(1,count),len(pool)))
    ingredients=_prompt_ingredients(prompt)
    lowered=prompt.lower()
    rules = _constraints(prompt, filters or [])
    if budget: rules["budget"] = int(budget)
    target_margin = max(50, min(80, int(target_margin or 70)))
    category_label=next((label for label, mapped in CATEGORY_MAP.items() if mapped==key), category)
    vibe_note={"Утренний дзен и эстетика":"Утренний дзен и эстетичная подача.","Энергия большого города":"Бодрый городской характер и яркий контраст вкусов.","Романтичный вечер":"Мягкая подача для неспешного романтичного вечера.","Лёгкий ЗОЖ и баланс":"Лёгкий баланс вкуса, текстуры и свежих ингредиентов."}.get(vibe, "")
    result=[]
    for item_index, (name,desc,price,nutrition) in enumerate(selected):
        if prompt and not inspiration:
            adjective="Острый " if "остр" in lowered else "Осенний " if any(w in lowered for w in ("осен", "тыкв", "корица")) else "Авторский " if "авторск" in lowered else ""
            food="бургер" if key=="burgers" else "десерт" if key in ("desserts","eastern_desserts") else "пицца" if key=="pizza" else "чай" if key in ("eastern_tea",) else "напиток" if key=="drinks" else "боул" if key=="bowls" else "блюдо"
            if ingredients:
                ingr=" и ".join(title for title, _ in ingredients[:3])
                suffix = ["Городской", "Предгорья", "Зелёный базар", "Алматинский"]
                name=f"{adjective}{food.capitalize()} «{suffix[len(result) % len(suffix)]}» с {ingr}"
                desc += " С добавлением " + " и ".join(display for _, display in ingredients[:3]) + "; вкус и подача собраны под ваш запрос."
            elif any(w in lowered for w in ("уют", "романт", "нежн")):
                desc += " Подача мягкая и уютная — для неспешного вечера в любимой кофейне."
            elif prompt:
                desc += " Идея адаптирована под ваш запрос и формат заведения."
            if any(word in lowered for word in ("навынос", "с собой", "takeaway")):
                desc += " Удобная подача навынос — для прогулки или короткого городского перерыва."
            elif any(word in lowered for word in ("романтич", "вечер", "свидан")):
                desc += " Подача рассчитана на неспешный романтичный вечер."
            elif any(word in lowered for word in ("лёгк", "легк", "зож", "баланс")):
                desc += " Лёгкий баланс вкуса и текстуры для бодрого дня."
            if any(word in lowered for word in ("кофейн", "кофейня", "матча-бар")):
                desc += " Создано для уютной кофейни и долгих разговоров за чашкой."
            elif any(word in lowered for word in ("восточ", "нео-восток")):
                desc += " Восточные пряности и щедрая подача в современной городской интерпретации."
            elif any(word in lowered for word in ("фастфуд", "бургерн", "стритфуд")):
                desc += " Яркая, удобная подача для быстрого городского перекуса."
        name, desc = _apply_food_constraints(name, desc, key, rules, prompt, item_index)
        if rules["vegan"]: desc += " Полностью растительный состав без продуктов животного происхождения."
        elif rules["vegetarian"]: desc += " Вегетарианский состав без мяса и рыбы."
        if rules["sugar_free"]: desc += " Без добавленного сахара."
        if rules["gluten_free"]: desc += " Без глютена."
        if rules["lactose_free"]: desc += " Без лактозы."
        if rules["nut_free"]: desc += " Без орехов."
        if rules["halal"]: desc += " Только халал-продукты."
        seasonal=f" Сезонный штрих — {season}." if season and not inspiration else ""
        desc += seasonal
        if vibe_note:
            desc += " " + vibe_note
        social=f"✨ {name}\n{desc}\n\nЗаходите за своим маленьким удовольствием 🤍\n#Алматы #кофейняалматы #almatycafe #вкусныйалматы"
        rows = _ingredient_rows(name, key, rules, prompt)
        food_cost = sum(row["purchase_price"] for row in rows)
        calculated = int(((Decimal(food_cost) / (Decimal(1) - Decimal(target_margin) / 100)) / 100).quantize(Decimal("1")) * 100)
        maximum = rules["budget"]
        if maximum and calculated > maximum:
            factor = max(.45, maximum / calculated)
            for row in rows: row["purchase_price"] = int(row["purchase_price"] * factor)
            food_cost = sum(row["purchase_price"] for row in rows)
            calculated = min(maximum, int((food_cost / (1-target_margin/100) + 99)//100*100))
            desc += " Экономичная рецептура адаптирована под заданный бюджет."
        allergens = [] if rules["vegan"] else (["молоко"] if key in ("desserts","bakery","drinks") else [])
        tags = [label for flag, label in (("vegan","веган"),("vegetarian","вегетарианское"),("sugar_free","без сахара"),("gluten_free","без глютена"),("lactose_free","без лактозы"),("nut_free","без орехов"),("spicy","острое"),("halal","халал")) if rules[flag]]
        result.append({"name":name,"description":desc,"price":calculated,"nutrition":nutrition,"social_post":social,
          "category":"Выбор Ками 🤍" if inspiration else category_label,"ingredients":rows,"food_cost":food_cost,
          "margin":round((calculated-food_cost)/calculated*100,1),"tags":tags,"allergens":allergens,
          "icon":_icon_type(key),"choice":bool(inspiration)})
    return result

REQUIRED_FIELDS = {"name","description","price","nutrition","social_post","category","ingredients","food_cost","margin","tags"}

def _validate(items):
    if not isinstance(items, list) or not items: raise ValueError("empty response")
    for item in items:
        if not REQUIRED_FIELDS <= item.keys() or float(item["price"]) <= 0 or not 0 <= float(item["margin"]) <= 100: raise ValueError("invalid schema")
        if not isinstance(item["ingredients"], list): raise ValueError("ingredients")
        total = sum(int(row["purchase_price"]) for row in item["ingredients"])
        if abs(total-int(item["food_cost"])) > 1: raise ValueError("food cost mismatch")
        item["food_cost"] = total; item["margin"] = round((int(item["price"])-total)/int(item["price"])*100, 1)
        item.setdefault("icon", "main"); item.setdefault("allergens", [])
    return items


ANIMAL_WORDS = ("говядин", "теляти", "свинин", "бекон", "ветчин", "куриц", "курин", "индейк",
                "ягн", "баран", "конин", "казы", "лосос", "форел", "тунц", "рыб", "кревет")
SPICY_WORDS = ("чили", "халапень", "остр", "шрирач", "табаско", "перечн")


def validate_constraints(items, prompt="", filters=()):
    """Reject an AI response that only claims compliance while keeping conflicting food."""
    rules = _constraints(prompt, filters)
    for item in items:
        ingredient_text = " ".join(str(row.get("name", "")) for row in item.get("ingredients", []))
        recipe = " ".join((str(item.get("name", "")), ingredient_text)).lower()
        if (rules["vegan"] or rules["vegetarian"]) and any(word in recipe for word in ANIMAL_WORDS):
            raise ValueError("animal product conflicts with vegetarian filter")
        if rules["spicy"] and not any(word in ingredient_text.lower() for word in SPICY_WORDS):
            raise ValueError("spicy ingredient is missing")
    return items

def generate_with_gemini(filters, api_key, model="gemini-2.5-flash"):
    prompt = ("Ты шеф и технолог кафе Алматы. Верни ТОЛЬКО JSON-массив из 3 разных объектов со строгими полями: "
      "name, description, price, nutrition, social_post, category, ingredients (массив объектов name, amount, purchase_price), "
      "food_cost, margin, tags, allergens, icon. Себестоимость строго равна сумме purchase_price; margin=(price-food_cost)/price*100. "
      "Только реально популярные и доступные в Алматы продукты; цены кафе Алматы 2025–2026 в тенге. "
      "Строго соблюдай ВСЕ фильтры одновременно в названии, описании и ingredients. Названия различны. "
      "При вегетарианском или веганском фильтре запрещены мясо, птица, рыба и морепродукты. "
      "При фильтре острое обязательно добавь в ingredients чили, халапеньо или острый соус. "
      f"Параметры: {json.dumps(filters, ensure_ascii=False)}")
    body = json.dumps({"contents":[{"parts":[{"text":prompt}]}],"generationConfig":{"responseMimeType":"application/json"}}).encode()
    req=urllib.request.Request(f"https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent?key={api_key}",data=body,headers={"Content-Type":"application/json"},method="POST")
    with urllib.request.urlopen(req, timeout=25) as response:
        answer=json.loads(response.read())['candidates'][0]['content']['parts'][0]['text']
    items = _validate(json.loads(answer))
    return validate_constraints(items, str(filters.get("prompt", "")), filters.get("filters", []))

