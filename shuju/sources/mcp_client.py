"""MCP (Model Context Protocol) 客户端"""

import json
import requests
from typing import Any, Dict, List, Optional
import pandas as pd


class MCPClient:
    """MCP over SSE (Server-Sent Events) 客户端"""

    def __init__(self, url: str, timeout: int = 60):
        self.url = url
        self.timeout = timeout
        self._tools: Optional[List[Dict]] = None

    def _post(self, payload: dict) -> Optional[dict]:
        headers = {
            'Accept': 'application/json, text/event-stream',
            'Content-Type': 'application/json',
        }
        r = requests.post(
            self.url, json=payload, headers=headers,
            timeout=self.timeout, stream=True,
        )
        r.encoding = 'utf-8'

        events = []
        current = []
        for raw_line in r.iter_lines(decode_unicode=True):
            if raw_line is None:
                continue
            if raw_line.startswith('data: '):
                current.append(raw_line[6:])
            elif raw_line == '' and current:
                events.append('\n'.join(current))
                current = []
        if current:
            events.append('\n'.join(current))

        for ev in events:
            try:
                return json.loads(ev)
            except json.JSONDecodeError:
                continue
        return None

    def list_tools(self) -> List[Dict]:
        if self._tools is not None:
            return self._tools
        result = self._post({
            'jsonrpc': '2.0', 'id': 1,
            'method': 'tools/list', 'params': {},
        })
        if result and 'result' in result:
            self._tools = result['result'].get('tools', [])
        return self._tools or []

    def call_tool(self, name: str, arguments: dict = None) -> Optional[Any]:
        result = self._post({
            'jsonrpc': '2.0', 'id': 2,
            'method': 'tools/call',
            'params': {
                'name': name,
                'arguments': arguments or {},
            },
        })
        if result is None:
            return None
        if 'error' in result:
            raise RuntimeError(f"MCP 调用错误: {result['error']}")
        content = result.get('result', {}).get('content', [])
        if not content:
            return None
        # Parse text type content as JSON
        for c in content:
            if c.get('type') == 'text':
                try:
                    return json.loads(c['text'])
                except json.JSONDecodeError:
                    return c['text']
        return None


def _get_client() -> MCPClient:
    """获取已配置的 MCP 客户端"""
    from ..config import load_config
    cfg = load_config()
    url = cfg.get('mcp', {}).get('tushare_url', '')
    if not url:
        raise RuntimeError(
            "未配置 Tushare MCP URL，请设置: shuju config set --mcp-url=你的URL"
        )
    return MCPClient(url)


# ═══════════════════════════════════════════
# 模块级函数 (供 CLI / api.py 调用)
# ═══════════════════════════════════════════

def tools() -> pd.DataFrame:
    """列出 MCP 服务器上所有可用工具"""
    client = _get_client()
    items = client.list_tools()
    rows = []
    for t in items:
        rows.append({
            '名称': t.get('name', ''),
            '描述': t.get('description', ''),
        })
    return pd.DataFrame(rows)


def call(name: str, **kwargs) -> Any:
    """调用 MCP 工具"""
    client = _get_client()
    return client.call_tool(name, kwargs)


def search(keyword: str) -> pd.DataFrame:
    """搜索 MCP 工具"""
    client = _get_client()
    items = client.list_tools()
    rows = []
    kw = keyword.lower()
    for t in items:
        if kw in t.get('name', '').lower() or kw in t.get('description', '').lower():
            rows.append({
                '名称': t.get('name', ''),
                '描述': t.get('description', ''),
            })
    return pd.DataFrame(rows)
