#!/usr/bin/env python3
"""Tests for json2sheet. Run: python3 test_json2sheet.py"""

import unittest

from json2sheet import flatten, json_to_rows


class TestFlatten(unittest.TestCase):
    def test_simple(self):
        flat, exp = flatten({"a": 1, "b": "x"})
        self.assertEqual(flat, {"a": "1", "b": "x"})
        self.assertEqual(exp, [])

    def test_nested(self):
        flat, _ = flatten({"user": {"name": "Ada", "age": 36}})
        self.assertEqual(flat, {"user.name": "Ada", "user.age": "36"})

    def test_deep_nested(self):
        flat, _ = flatten({"a": {"b": {"c": "d"}}})
        self.assertEqual(flat, {"a.b.c": "d"})

    def test_scalar_list_joined(self):
        flat, _ = flatten({"tags": ["red", "blue"]})
        self.assertEqual(flat, {"tags": "red; blue"})

    def test_none_and_bool(self):
        flat, _ = flatten({"x": None, "y": True, "z": False})
        self.assertEqual(flat, {"x": "", "y": "true", "z": "false"})

    def test_list_of_dicts_becomes_expansion(self):
        flat, exp = flatten({"id": 1, "items": [{"sku": "a"}, {"sku": "b"}]})
        self.assertEqual(flat, {"id": "1"})
        self.assertEqual(exp, [("items", [{"sku": "a"}, {"sku": "b"}])])


class TestJsonToRows(unittest.TestCase):
    def test_list_of_records(self):
        cols, rows = json_to_rows([{"a": 1}, {"a": 2, "b": 3}])
        self.assertEqual(cols, ["a", "b"])
        self.assertEqual(len(rows), 2)
        self.assertEqual(rows[1], {"a": "2", "b": "3"})

    def test_single_object_is_one_row(self):
        cols, rows = json_to_rows({"name": "K", "kind": "organism"})
        self.assertEqual(len(rows), 1)

    def test_api_wrapper_unwrapped(self):
        cols, rows = json_to_rows({"results": [{"id": 1}, {"id": 2}]})
        self.assertEqual(len(rows), 2)
        self.assertEqual(cols, ["id"])

    def test_list_of_dicts_expands_rows(self):
        cols, rows = json_to_rows([{"order": 7, "items": [{"sku": "a"}, {"sku": "b"}]}])
        self.assertEqual(len(rows), 2)
        self.assertEqual(rows[0]["order"], "7")
        self.assertEqual(rows[0]["items.sku"], "a")
        self.assertEqual(rows[1]["items.sku"], "b")

    def test_column_order_first_seen(self):
        cols, _ = json_to_rows([{"b": 1, "a": 2}, {"c": 3}])
        self.assertEqual(cols, ["b", "a", "c"])

    def test_scalar_root(self):
        cols, rows = json_to_rows(42)
        self.assertEqual(rows, [{"value": "42"}])

    def test_unicode(self):
        cols, rows = json_to_rows([{"name": "Zoë", "city": "São Paulo"}])
        self.assertEqual(rows[0]["name"], "Zoë")


if __name__ == "__main__":
    unittest.main()
