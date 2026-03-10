from bs4 import BeautifulSoup


class ParsingService:
    def extract_items(self, html: str, base_url: str, selector: str | None = None) -> list[dict]:
        soup = BeautifulSoup(html, 'html.parser')
        nodes = soup.select(selector) if selector else soup.select('a[href]')
        items = []
        for node in nodes[:50]:
            href = node.get('href')
            text = node.get_text(' ', strip=True)
            if href and text:
                items.append({'title': text[:500], 'url': href, 'snippet': text[:500]})
        if not items:
            title = (soup.title.string.strip() if soup.title and soup.title.string else base_url)
            items.append({'title': title[:500], 'url': base_url, 'snippet': soup.get_text(' ', strip=True)[:500]})
        return items
