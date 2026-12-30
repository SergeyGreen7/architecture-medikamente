"""Локальная проверка метаданных исходящего направления из DFD 05."""

import json
from pathlib import Path
import unittest

POLICY = json.loads(Path(__file__).with_name("lab-policy.json").read_text(encoding="utf-8"))


def check_contract(fields, *, purpose, recipient):
    """Проверить проекцию полей и вернуть наследуемые теги для каждого поля."""
    if purpose != POLICY["purpose"] or recipient != POLICY["recipient"]:
        raise ValueError("Не согласованы цель или получатель")
    if fields.keys() != POLICY["allowed_fields"].keys():
        raise ValueError("Изменился состав направления")

    result = {}
    for name, origin in fields.items():
        tags = POLICY["sources"].get(origin)
        if not tags or not set(tags).issubset(POLICY["allowed_tags"]):
            raise ValueError(f"Отсутствуют или запрещены теги поля {name}")
        if origin != POLICY["allowed_fields"][name]:
            raise ValueError(f"Не согласован источник поля {name}")
        result[name] = tags
    return result


class LabOrderTest(unittest.TestCase):
    fields = {"order_token": "D05.order_token", "test_code": "D05.test_code"}
    context = {"purpose": "lab_order", "recipient": "laboratory"}

    def test_inheritance(self):
        tags = check_contract(self.fields, **self.context)
        self.assertIn("Data.Health", tags["test_code"])
        self.assertIn("Data.Link", tags["order_token"])

    def test_fields(self):
        for fields in (
            {**self.fields, "phone": "D01.phone"},
            {"test_code": "D05.test_code"},
            {**self.fields, "order_token": "D01.full_name"},
            {**self.fields, "test_code": "D06.diagnosis"},
            {**self.fields, "test_code": "D05.unknown"},
        ):
            with self.subTest(fields=fields), self.assertRaises(ValueError):
                check_contract(fields, **self.context)

    def test_context(self):
        for change in ({"purpose": "analytics"}, {"recipient": "warehouse"}):
            with self.subTest(change=change), self.assertRaises(ValueError):
                check_contract(self.fields, **{**self.context, **change})


if __name__ == "__main__":
    unittest.main(verbosity=2)
