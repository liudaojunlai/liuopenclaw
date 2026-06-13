import httpx
import html2text

from langchain_core.tools import tool


@tool
async def fetch_url(url: str) -> str:
    """获取网页内容并转换为 Markdown 格式。自动清洗 HTML。"""
    try:
        async with httpx.AsyncClient(timeout=15.0, follow_redirects=True) as client:
            response = await client.get(url, headers={"User-Agent": "Mini-OpenClaw/1.0"})
            response.raise_for_status()
    except httpx.TimeoutException:
        return "ERROR: 请求超时 (15s)"
    except httpx.HTTPStatusError as e:
        return f"ERROR: HTTP {e.response.status_code}"
    except Exception as e:
        return f"ERROR: {e}"

    converter = html2text.HTML2Text()
    converter.ignore_links = False
    converter.ignore_images = True
    converter.body_width = 0
    text = converter.handle(response.text)

    max_length = 5000
    if len(text) > max_length:
        text = text[:max_length] + "\n\n...[内容已截断]"
    return text
