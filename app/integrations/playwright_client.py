from app.core.config import get_settings

settings = get_settings()


async def fetch_dynamic_html(url: str) -> str:
    if not settings.playwright_enabled:
        raise RuntimeError('Playwright is disabled in settings')
    from playwright.async_api import async_playwright

    async with async_playwright() as p:
        browser = await p.chromium.launch(headless=True)
        page = await browser.new_page()
        await page.goto(url, wait_until='networkidle')
        html = await page.content()
        await browser.close()
        return html
