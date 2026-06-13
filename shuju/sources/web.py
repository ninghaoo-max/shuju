"""通用 Web 数据抓取"""

import requests
from bs4 import BeautifulSoup
from typing import Optional, Dict, List

from ..config import load_config
from ..utils.helpers import retry


session = requests.Session()
session.headers.update({
    "User-Agent": (
        "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
        "AppleWebKit/537.36 (KHTML, like Gecko) "
        "Chrome/120.0.0.0 Safari/537.36"
    )
})


@retry(max_tries=3)
def fetch(url: str, params: dict = None, headers: dict = None,
          output: str = "text") -> Optional[str | List[Dict]]:
    """通用 HTTP 抓取, output: text/html/json"""
    cfg = load_config()
    kwargs = {"timeout": cfg["network"]["timeout"]}
    if headers:
        kwargs["headers"] = {**session.headers, **headers}
    if cfg["network"].get("proxy"):
        kwargs["proxies"] = {"http": cfg["network"]["proxy"],
                             "https": cfg["network"]["proxy"]}

    resp = session.get(url, params=params, **kwargs)
    resp.raise_for_status()

    if output == "json":
        return resp.json()
    return resp.text


def parse_html(html: str, css_selector: str = None, attr: str = None
               ) -> List[Dict[str, str]]:
    """解析 HTML, 按 CSS 选择器提取数据"""
    soup = BeautifulSoup(html, "lxml")
    if not css_selector:
        return [{"text": soup.get_text(strip=True)}]
    elements = soup.select(css_selector)
    results = []
    for el in elements:
        if attr:
            val = el.get(attr, "")
        else:
            val = el.get_text(strip=True)
        results.append({"tag": el.name, "value": val})
    return results


def extract_tables(html: str) -> List[Dict]:
    """提取 HTML 中所有表格"""
    soup = BeautifulSoup(html, "lxml")
    tables = []
    for i, table in enumerate(soup.find_all("table")):
        rows = []
        for tr in table.find_all("tr"):
            cells = [td.get_text(strip=True) for td in tr.find_all(["td", "th"])]
            if cells:
                rows.append(cells)
        tables.append({"index": i, "rows": rows})
    return tables
