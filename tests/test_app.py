import unittest

from app import app


class TestWebApp(unittest.TestCase):
    def setUp(self):
        self.client = app.test_client()

    def test_index_page(self):
        r = self.client.get("/")
        self.assertEqual(r.status_code, 200)
        self.assertIn(b"Bracket Checker", r.data)

    def test_static_files(self):
        self.assertEqual(self.client.get("/static/app.js").status_code, 200)
        self.assertEqual(self.client.get("/static/style.css").status_code, 200)

    def test_health(self):
        self.assertEqual(self.client.get("/health").get_json(), {"status": "ok"})

    def test_balanced(self):
        d = self.client.post("/api/check", json={"text": "({[]})"}).get_json()
        self.assertTrue(d["balanced"])
        self.assertEqual(d["steps"][-1]["action"], "done")

    def test_mismatch(self):
        d = self.client.post("/api/check", json={"text": "([)]"}).get_json()
        self.assertFalse(d["balanced"])
        self.assertEqual(d["error_index"], 2)
        self.assertEqual(d["steps"][-1]["action"], "error")

    def test_empty_text(self):
        d = self.client.post("/api/check", json={"text": ""}).get_json()
        self.assertTrue(d["balanced"])

    def test_bad_input(self):
        self.assertEqual(self.client.post("/api/check", json={"text": 5}).status_code, 400)
        self.assertEqual(self.client.post("/api/check", data="x").get_json()["balanced"], True)

    def test_too_long(self):
        self.assertEqual(self.client.post("/api/check", json={"text": "(" * 5000}).status_code, 413)


if __name__ == "__main__":
    unittest.main()
