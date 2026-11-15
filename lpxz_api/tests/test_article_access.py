import sqlite3
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from lpxz_api import create_app
from lpxz_api.config import Config
from lpxz_api.core.db import execute
from lpxz_api.core.security import generate_token
from lpxz_api.core.utils import render_markdown


class ArticleAccessTest(unittest.TestCase):
    def setUp(self):
        temp_dir = tempfile.TemporaryDirectory()
        self.addCleanup(temp_dir.cleanup)

        class TestConfig(Config):
            TESTING = True
            SECRET_KEY = "article-test-secret"
            JWT_SECRET_KEY = "admin-test-secret"
            DATABASE = str(Path(temp_dir.name) / "articles.sqlite")
            ENABLE_SCHEDULER = False

        schema = Path(__file__).resolve().parents[1] / "core" / "schema.sql"
        with sqlite3.connect(TestConfig.DATABASE) as connection:
            connection.executescript(schema.read_text())
            connection.executemany(
                "insert into article (id, title, content, description, password, is_published) "
                "values (?, 'title', 'Secret body', 'Secret summary', ?, ?)",
                [(1, "密码123", 1), (2, "密码123", 1), (3, "", 1), (4, "密码123", 0)],
            )

        self.app = create_app(TestConfig)
        self.client = self.app.test_client()

    def detail(self, article_id, token=None):
        headers = {"Authorization": f"Bearer {token}"} if token else {}
        return self.client.get(f"/api/article?id={article_id}", headers=headers)

    def unlock(self, article_id=1, password="密码123"):
        return self.client.post(
            "/api/checkArticlePassword", json={"articleId": article_id, "password": password}
        )

    def test_anonymous_direct_request_and_public_list_hide_protected_data(self):
        for token in (None, "1", "forged-token"):
            response = self.detail(1, token)
            self.assertEqual(response.status_code, 403)
            self.assertNotIn("data", response.get_json())
        public = self.detail(3).get_json()["data"]
        self.assertNotIn("password", public)
        articles = self.client.get("/api/articles").get_json()["data"]["list"]
        protected = next(article for article in articles if article["id"] == 1)
        self.assertTrue(protected["privacy"])
        self.assertNotIn("password", protected)
        self.assertNotIn("Secret summary", protected["description"])

    def test_valid_grant_is_private_bound_to_one_article_and_expires(self):
        with patch("itsdangerous.TimestampSigner.get_timestamp", return_value=100):
            unlock = self.unlock()
        data = unlock.get_json()["data"]
        self.assertIn("no-store", unlock.headers["Cache-Control"])

        with patch("itsdangerous.TimestampSigner.get_timestamp", return_value=101):
            response = self.detail(1, data["token"])
            self.assertEqual(response.status_code, 200)
            self.assertIn("Secret body", response.get_json()["data"]["content"])
            self.assertNotIn("password", response.get_json()["data"])
            self.assertEqual(response.headers["Cache-Control"], "private, no-store")
            self.assertEqual(self.detail(2, data["token"]).status_code, 403)

        with patch("itsdangerous.TimestampSigner.get_timestamp", return_value=101 + data["expiresIn"]):
            self.assertEqual(self.detail(1, data["token"]).status_code, 403)

    def test_password_change_revokes_access_and_logs_omit_passwords(self):
        token = self.unlock().get_json()["data"]["token"]
        with self.app.app_context():
            execute("update article set password = 'new-password' where id = 1")
        self.assertEqual(self.detail(1, token).status_code, 403)
        self.assertEqual(self.unlock().status_code, 403)
        self.assertEqual(self.unlock(4).status_code, 404)
        with sqlite3.connect(self.app.config["DATABASE"]) as connection:
            parameters = connection.execute(
                "select param from visit_log where uri = '/api/checkArticlePassword'"
            ).fetchall()
        self.assertTrue(parameters)
        self.assertTrue(all("password" not in param for (param,) in parameters))

    def test_only_an_admin_identity_can_read_without_an_article_grant(self):
        with self.app.app_context():
            tokens = {}
            for name, role in (("operator", "ROLE_admin"), ("reader", "reader")):
                execute("insert into user (username, password, role) values (?, '', ?)", (name, role))
                tokens[name] = generate_token({"username": name, "role": role})
        self.assertEqual(self.detail(1, tokens["operator"]).status_code, 200)
        self.assertEqual(self.detail(1, tokens["reader"]).status_code, 403)
        self.assertEqual(self.detail(4, tokens["operator"]).status_code, 404)

    def test_markdown_preserves_article_features_without_active_html(self):
        result = render_markdown(r"""
## Start

[Jump](#start)

```python
print(1)
```

\(x_1 < x_2\)

<img src="/picture.png" alt="Example" onerror="alert(1)">
<a href="javascript:alert(1)">Bad</a>
<script>alert(1)</script>
""")
        for expected in ('id="start"', 'href="#start"', 'class="language-python"',
                         'class="arithmatex"', r'\(x_1 &lt; x_2\)', 'src="/picture.png"'):
            self.assertIn(expected, result)
        for blocked in ("onerror", "javascript:", "<script", "alert"):
            self.assertNotIn(blocked, result)
