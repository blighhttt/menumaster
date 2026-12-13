import json
from django.test import TestCase, override_settings
from django.urls import reverse
from .generator import generate_items, _validate


class GeneratorTests(TestCase):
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
