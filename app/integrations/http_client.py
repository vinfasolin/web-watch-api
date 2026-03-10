import httpx


async def fetch_text(url: str, timeout: int = 20) -> str:
    async with httpx.AsyncClient(
        timeout=timeout,
        follow_redirects=True,
        verify=False,
    ) as client:
        response = await client.get(url)
        response.raise_for_status()
        return response.text