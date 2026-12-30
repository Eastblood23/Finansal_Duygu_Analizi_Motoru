import sys
import unittest
from types import SimpleNamespace
from unittest.mock import AsyncMock, patch


class SourceTests(unittest.IsolatedAsyncioTestCase):
    async def test_rss_redirects_are_followed_and_entries_preserved(self):
        # Do not load the model for an HTTP/parser regression test.
        with patch.dict(sys.modules, {'app.services.nlp_service': SimpleNamespace(analyze_sentiment=None)}):
            from app.services import collector_service
        rss = b'''<rss version="2.0"><channel><title>Test</title><item>
        <title>Market update</title><link>https://example.com/news/1</link>
        <description>&lt;p&gt;Market summary&lt;/p&gt;</description>
        <pubDate>Thu, 12 Nov 2026 07:00:00 GMT</pubDate></item></channel></rss>'''
        response = SimpleNamespace(content=rss, raise_for_status=lambda: None)
        client = SimpleNamespace(get=AsyncMock(return_value=response))
        for fetch, source, asset in [
            (collector_service.fetch_yahoo_finance_rss, 'YAHOO_FINANCE', 'GENERAL'),
            (lambda: collector_service.fetch_crypto_rss('COINTELEGRAPH', 'https://cointelegraph.com/rss'), 'COINTELEGRAPH', 'CRYPTO'),
        ]:
            with self.subTest(source=source):
                with patch.object(collector_service.httpx, 'AsyncClient') as factory:
                    factory.return_value.__aenter__ = AsyncMock(return_value=client)
                    factory.return_value.__aexit__ = AsyncMock(return_value=False)
                    items = await fetch()
                    self.assertTrue(factory.call_args.kwargs['follow_redirects'])
                    self.assertEqual(factory.call_args.kwargs['timeout'], 10)
                    self.assertEqual(len(items), 1)
                    self.assertEqual(items[0]['source'], source)
                    self.assertEqual(items[0]['asset_type'], asset)
                    self.assertIn('Market summary', items[0]['content'])


class LowSignalTitleTests(unittest.TestCase):
    def test_retail_clickbait_is_filtered_but_market_news_is_kept(self):
        with patch.dict(sys.modules, {'app.services.nlp_service': SimpleNamespace(analyze_sentiment=None)}):
            from app.services.collector_service import is_low_signal_title
        for title in ["Prediction: A $1,000 Investment in AMD Stock Will Be Worth This Much",
                      "Should You Buy Boeing Stock Now Or Wait?",
                      "If You Invest $1,000 in VOO Today, Here's What History Says",
                      "If You Have $100 a Month to Invest, Here's the No. 1 ETF"]:
            self.assertTrue(is_low_signal_title(title), title)
        for title in ["Stock Market Today, Dec. 29: Nasdaq Slides as Micron Leads Tech Sell-Off",
                      "Fed minutes, AI financing and cyberattacks - what's moving markets",
                      "Why Micron Stock Keeps Falling", "", None]:
            self.assertFalse(is_low_signal_title(title), title)


if __name__ == '__main__':
    unittest.main()
