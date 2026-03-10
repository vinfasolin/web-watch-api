from app.integrations.http_client import fetch_text
from app.integrations.playwright_client import fetch_dynamic_html
from app.services.parsing_service import ParsingService


class ScrapingService:
    def __init__(self):
        self.parser = ParsingService()

    async def run(self, source) -> list[dict]:
        html = await (fetch_dynamic_html(source.url) if source.scrape_mode == 'playwright' else fetch_text(source.url))
        return self.parser.extract_items(html, source.url, source.selector)
