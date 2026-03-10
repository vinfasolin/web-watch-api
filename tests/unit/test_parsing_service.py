from app.services.parsing_service import ParsingService


def test_extract_items_from_html():
    html = '<html><body><a href="/news">Hello</a></body></html>'
    items = ParsingService().extract_items(html, 'https://example.com')
    assert items[0]['title'] == 'Hello'
