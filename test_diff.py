import unittest
from config_diff import diff

class DiffTests(unittest.TestCase):
    def test_values_and_paths(self):
        self.assertEqual(diff({"port": 1}, {"port": 2}),
            [{"path": "/port", "kind": "changed", "before": 1, "after": 2}])

    def test_secret_values_hidden(self):
        result = diff({"auth": {"apiKey": "old"}}, {"auth": {"apiKey": "new"}})
        self.assertEqual(result, [{"path": "/auth/apiKey", "kind": "changed",
                                   "before": "[REDACTED]", "after": "[REDACTED]"}])

    def test_added_nested_and_array(self):
        result = diff({}, {"settings": [{"password":"fake-private", "port": 80}]})
        self.assertNotIn("fake-private", str(result))
        self.assertEqual(result[0]["after"][0]["port"], 80)

    def test_removed_object(self):
        result = diff({"credentials":{"value":"private"}}, {})
        self.assertNotIn("private", str(result))
        self.assertEqual(result[0]["kind"], "removed")

    def test_unchanged_and_boolean_distinct(self):
        self.assertEqual(diff({"a":[1]}, {"a":[1]}), [])
        self.assertEqual(diff({"a":True}, {"a":1})[0]["kind"], "changed")

    def test_path_escape(self):
        self.assertEqual(diff({}, {"a/~": 1})[0]["path"], "/a~1~0")

    def test_invalid_root(self):
        with self.assertRaises(ValueError):
            diff([], {})

if __name__ == "__main__":
    unittest.main()
