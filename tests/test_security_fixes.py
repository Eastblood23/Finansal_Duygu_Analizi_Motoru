import hashlib
import sys
import unittest
from types import SimpleNamespace
from unittest.mock import AsyncMock, MagicMock, patch
from uuid import uuid4

import httpx
from fastapi import FastAPI, Request
from slowapi import _rate_limit_exceeded_handler
from slowapi.errors import RateLimitExceeded

from app.api import watchlist_routes
from app.auth import get_current_user, get_password_hash, verify_password
from app.database import get_db
from app.limiter import limiter


class PasswordFormatTests(unittest.TestCase):
    def test_legacy_and_versioned_hashes_verify(self):
        password = "independent-test-password"
        salt = b"0123456789abcdef"
        digest = hashlib.pbkdf2_hmac("sha256", password.encode(), salt, 600000).hex()
        for stored in (get_password_hash(password), f"pbkdf2_sha256$600000${salt.hex()}${digest}"):
            with self.subTest(format=stored.split("$")[0][:13]):
                self.assertTrue(verify_password(password, stored))
                self.assertFalse(verify_password(password + "x", stored))

    def test_malformed_or_out_of_range_hashes_are_rejected(self):
        for stored in ("", "pbkdf2_sha256$1$00$00", "pbkdf2_sha256$999999999$00$00", "pbkdf2_sha256$x$00$00"):
            self.assertFalse(verify_password("password", stored))


class FeedUrlTests(unittest.TestCase):
    def test_only_web_urls_are_accepted(self):
        with patch.dict(sys.modules, {"app.services.nlp_service": SimpleNamespace(analyze_sentiment=None)}):
            from app.services.collector_service import is_web_url
        self.assertTrue(is_web_url("https://example.com/news/1"))
        self.assertTrue(is_web_url("http://example.com/news/1"))
        for url in (None, "", "javascript:alert(1)", "data:text/html,x", "//example.com", "https://",
                    "http://[invalid", "https://example.com/" + "a" * 1000):
            with self.subTest(url=str(url)[:30]):
                self.assertFalse(is_web_url(url))


class WatchlistTests(unittest.IsolatedAsyncioTestCase):
    async def asyncSetUp(self):
        marker = "watch-test-" + uuid4().hex
        result = MagicMock()
        result.scalars.return_value.first.return_value = object()  # Already watched.
        self.db = SimpleNamespace(execute=AsyncMock(return_value=result))
        app = FastAPI()
        app.state.limiter = limiter
        app.add_exception_handler(RateLimitExceeded, _rate_limit_exceeded_handler)
        app.include_router(watchlist_routes.router, prefix="/api/watchlist")

        async def fake_db():
            yield self.db

        async def fake_user(request: Request):
            request.state.authenticated_user_id = marker
            return SimpleNamespace(id=marker)

        app.dependency_overrides[get_db] = fake_db
        app.dependency_overrides[get_current_user] = fake_user
        self.client = httpx.AsyncClient(transport=httpx.ASGITransport(app=app), base_url="https://test")

    async def asyncTearDown(self):
        await self.client.aclose()

    async def add(self, asset_type):
        return await self.client.post("/api/watchlist/", json={"asset_type": asset_type})

    async def test_unknown_assets_never_reach_database(self):
        for asset in ("", "DOGE", "x" * 5000, "<script>"):
            self.assertEqual((await self.add(asset)).status_code, 422)
        self.db.execute.assert_not_awaited()

    async def test_every_frontend_asset_is_accepted_then_limited(self):
        assets = ["GENERAL", "CRYPTO", "USD_TRY", "EUR_TRY", "GOLD", "BTC", "BIST100"]
        for n in range(30):
            self.assertEqual((await self.add(assets[n % len(assets)])).status_code, 400)
        self.assertEqual((await self.add("BTC")).status_code, 429)


if __name__ == "__main__":
    unittest.main()
