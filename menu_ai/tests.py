import json
from django.test import TestCase, override_settings
from django.urls import reverse
from .generator import generate_items, validate_constraints, _validate


class GeneratorTests(TestCase):
    def test_vegetarian_spicy_burgers_change_recipe_and_ingredients(self):
        items = generate_items("Крафтовые бургеры", 3, prompt="бургер с грибами с соусом",
                               filters=["вегетарианское", "острое"])
        self.assertEqual(len(items), 3)
        for item in items:
            content = " ".join([item["name"], item["description"],
                                *[row["name"] for row in item["ingredients"]]]).lower()
            self.assertIn("гриб", content)
            self.assertIn("чили", content)
            validate_constraints([item], "", ["вегетарианское", "острое"])

    def test_constraint_validator_rejects_contradictory_ai_result(self):
        item = {"name":"Острый бургер с курицей", "description":"Острый бургер", "ingredients":[{"name":"чили"}]}
        with self.assertRaises(ValueError):
            validate_constraints([item], "", ["вегетарианское", "острое"])

    @override_settings(LLM_API_KEY="", MIDDLEWARE=[])
    def test_api_applies_all_filters_to_single_and_full_set(self):
        payload = {"venue":"Крафтовый фастфуд & Бургерная", "category":"Крафтовые бургеры",
                   "prompt":"бургер с грибами с соусом", "filters":["вегетарианское", "острое"]}
        for endpoint in ("generate", "generate_set"):
            response = self.client.post(reverse(endpoint), data=json.dumps(payload), content_type="application/json")
            self.assertEqual(response.status_code, 200)
            for item in response.json()["items"]:
                validate_constraints([item], payload["prompt"], payload["filters"])

    def test_cost_margin_budget_and_filters(self):
        items = generate_items("Боулы", 3, "Зима — уют после Медеу и Шымбулака", "Лёгкий ЗОЖ и баланс",
            "Современное кафе & Матча-бар", "веганский боул до 3000 тенге", False, ["без сахара"], 70, 3000)
        self.assertEqual(len({item["name"] for item in items}), 3)
        for item in items:
            self.assertLessEqual(item["price"], 3000)
            self.assertEqual(item["food_cost"], sum(row["purchase_price"] for row in item["ingredients"]))
            self.assertIn("веган", item["tags"])
            self.assertIn("без сахара", item["tags"])
            self.assertIn("Медеу", item["description"])

    def test_validator_rejects_fake_cost(self):
        with self.assertRaises(ValueError):
            _validate([{"name":"x","description":"x","price":1000,"nutrition":"x","social_post":"x",
                "category":"x","ingredients":[{"purchase_price":100}],"food_cost":200,"margin":80,"tags":[]}])

    @override_settings(LLM_API_KEY="", MIDDLEWARE=[])
    def test_nonsense_prompt_returns_soft_warning(self):
        response = self.client.post(reverse("generate"), data=json.dumps({
            "venue":"Современное кафе & Матча-бар", "category":"Боулы", "prompt":"asdfgh 12345"
        }), content_type="application/json")
        self.assertEqual(response.status_code, 200)
        self.assertIn("Не получилось понять", response.json()["warning"])
